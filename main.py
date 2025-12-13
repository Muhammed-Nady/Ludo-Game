import tkinter as tk
import tkinter.messagebox
from time import sleep
from random import choice, randint
from PIL import ImageTk, Image

from settings import *
from board import *


class Coin:
    def __init__(self, master, x, y, color, path_list, flag, is_computer=False):
        self.canvas = master
        self.curr_x = x
        self.curr_y = y
        self.home_x = x
        self.home_y = y
        self.color = color
        self.curr_index = -1
        self.coin = ImageTk.PhotoImage(Image.open("./assets/{}.png".format(color)))
        self.img = self.canvas.create_image(x, y, anchor=tk.NW, image=self.coin)
        self.canvas.tag_bind(self.img, "<1>", self.moveCoin)
        self.disable = True
        self.path_list = path_list
        self.flag = flag
        self.win = 0
        self.pad_x = 0
        self.is_computer = is_computer

    def moveCoin(self, event):
        # Only allow human player to click
        if self.is_computer:
            return

        if self.disable:
            return

        roll = Dice.roll
        if len(roll) == 0:
            return

        if roll[-1] == 6:
            tkinter.messagebox.showerror("Error", "You got 6, Please Roll Again")
            return

        if len(roll) != 0:
            n = len(self.path_list)
            max_moves = n - self.curr_index - 1
            if max_moves < roll[0]:
                return

        self.execute_move(roll[0])

    def execute_move(self, dice_value):
        """Execute a move with the given dice value"""
        check = (False, 0, 0)
        congrats = False

        if self.is_at_home():
            if 6 in Dice.roll:
                check = self.can_attack(0)
                self.canvas.coords(
                    self.img,
                    self.path_list[0][0] + 4 + self.pad_x,
                    self.path_list[0][1] + 4,
                )
                self.curr_x = self.path_list[0][0]
                self.curr_y = self.path_list[0][1]
                self.curr_index = 0
                Dice.remove_by_index(6)
        else:
            check = self.can_attack(self.curr_index + dice_value)
            for i in range(dice_value - 1):
                self.curr_index += 1
                self.canvas.coords(
                    self.img,
                    self.path_list[self.curr_index][0] + 4,
                    self.path_list[self.curr_index][1] + 4,
                )
                self.curr_x = self.path_list[self.curr_index][0]
                self.curr_y = self.path_list[self.curr_index][1]
                self.canvas.update()
                sleep(0.05)

            self.curr_index += 1
            self.canvas.coords(
                self.img,
                self.path_list[self.curr_index][0] + 4 + self.pad_x,
                self.path_list[self.curr_index][1] + 4,
            )
            self.curr_x = self.path_list[self.curr_index][0]
            self.curr_y = self.path_list[self.curr_index][1]
            if check[0]:
                colors[check[1]][check[2]].goto_home()

            self.canvas.update()
            sleep(0.05)
            Dice.remove()
            if self.curr_index == len(self.path_list) - 1:
                self.win = 1
                if not self.is_computer:
                    tkinter.messagebox.showinfo(
                        "INFO", "!! Congratulations !!\nPlease Roll Dice Again"
                    )
                congrats = self.congratulations()

            if check[0]:
                if not self.is_computer:
                    tkinter.messagebox.showinfo(
                        "INFO",
                        "You killed another coin! Now you get another chance.\nPlease Roll Dice Again",
                    )
                congrats = self.congratulations()

        if self.is_player_won():
            winner_name = "You" if not self.is_computer else self.color.title()
            tkinter.messagebox.showinfo(
                "INFO", "{} Win{}!".format(winner_name, "" if self.is_computer else "")
            )
            position.append(self.player.title())
            Dice.roll = []
            Dice.set(self.flag)

        if self.is_gameover():
            root.quit()

        if not check[0] and not congrats:
            if len(Dice.roll):
                Dice.check_move_possibility()
            self.next_turn()

    def can_move(self, dice_value):
        """Check if this coin can move with the given dice value"""
        if self.is_at_home():
            return dice_value == 6
        else:
            n = len(self.path_list)
            max_moves = n - self.curr_index - 1
            return max_moves >= dice_value

    def congratulations(self):
        Dice.update_state()
        Dice.set(self.flag - 1)
        return True

    def change_state(self, flag):
        if flag == self.flag:
            self.disable = False
        else:
            self.disable = True

    def is_at_home(self):
        return self.curr_x == self.home_x and self.curr_y == self.home_y

    def check_home(self):
        count = 0
        for goti in colors[self.flag]:
            if goti.is_at_home():
                count += 1
        return count

    def is_player_won(self):
        reached = 0
        for goti in colors[self.flag]:
            if goti.win:
                reached += 1
        return reached == 4

    def is_gameover(self):
        color_reached = 0

        for i in range(4):
            game = 0
            for color in colors[i]:
                if color.win:
                    game += 1
            if game == 4:
                color_reached += 1

        if color_reached == 3:
            tkinter.messagebox.showinfo(
                "Game Over", "\n\n1. {}\n\n2. {}\n\n3. {}".format(*position)
            )
        else:
            return False
        return True

    def can_attack(self, idx):
        max_pad = 0
        count_a = 0
        x = self.path_list[idx][0]
        y = self.path_list[idx][1]
        for i in range(4):
            for j in range(4):
                if colors[i][j].curr_x == x and colors[i][j].curr_y == y:
                    if colors[i][j].pad_x > max_pad:
                        max_pad = colors[i][j].pad_x
                    count_a += 1

        if not self.path_list[idx][2]:
            for i in range(4):
                count = 0
                jdx = 0
                for j in range(4):
                    if (
                        colors[i][j].curr_x == x
                        and colors[i][j].curr_y == y
                        and colors[i][j].color != self.color
                    ):
                        count += 1
                        jdx = j

                if count != 0 and count != 2:
                    self.pad_x = max_pad + 4
                    return (True, i, jdx)

        if count_a != 0:
            self.pad_x = max_pad + 4
        else:
            self.pad_x = 0
        return (False, 0, 0)

    def goto_home(self):
        self.canvas.coords(self.img, self.home_x, self.home_y)
        self.curr_x = self.home_x
        self.curr_y = self.home_y
        self.curr_index = -1

    def next_turn(self):
        if len(Dice.roll) == 0:
            Dice.set(self.flag)

    def set_playername(self, player):
        self.player = player


class Dice:

    chance = 0
    roll = []
    append_state = False

    @classmethod
    def evaluate_move(cls, coin, dice_value):
        """
        Scoring system for MiniMax (one-step evaluation)
        Higher score = better move
        """

        score = 0

        # 1. Reward winning
        if not coin.is_at_home():
            if coin.curr_index + dice_value == len(coin.path_list) - 1:
                score += 1000

        # 2. Reward attacking
        if coin.is_at_home():
            target_idx = 0
        else:
            target_idx = coin.curr_index + dice_value

        will_attack, enemy_flag, enemy_jdx = coin.can_attack(target_idx)
        if will_attack:
            score += 500

        # 3. Reward progress (moving forward)
        score += (coin.curr_index + dice_value) * 2

        # 4. Add bonus for leaving home
        if coin.is_at_home() and dice_value == 6:
            score += 100

        # 5. Penalize moves putting coin on a killing square
        # Loop through all opponent coins and see if they can kill us next move
        target_x = coin.path_list[target_idx][0]
        target_y = coin.path_list[target_idx][1]

        for i in range(4):
            if i == coin.flag:
                continue

            for opp in colors[i]:
                # Opponent can kill if in range 1–6 behind and path is same
                if opp.curr_index != -1:
                    if opp.curr_index < target_idx and target_idx - opp.curr_index <= 6:
                        # Coin risks death
                        score -= 200

        return score

    @classmethod
    def rolling(cls):
        temp = choice(range(1, 9))
        if temp > 6:
            temp = 6

        if len(cls.roll) == 0 or cls.roll[-1] == 6 or cls.append_state:
            cls.roll.append(temp)
            cls.append_state = False

        dice = {
            1: "de1.png",
            2: "de2.png",
            3: "de3.png",
            4: "de4.png",
            5: "de5.png",
            6: "de6.png",
        }.get(cls.roll[-1], None)

        img = ImageTk.PhotoImage(Image.open("./assets/{}".format(dice)))
        image_label = tk.Label(
            ludo.get_frame(), width=100, height=100, image=img, bg=Color.CYAN
        )
        image_label.image = img
        image_label.place(x=250, y=300)

        roll_label = tk.Label(
            ludo.get_frame(),
            text="{}".format(" | ".join([str(x) for x in cls.roll])),
            font=(None, 20),
            width=30,
            height=3,
            borderwidth=3,
            relief=tk.RAISED,
        )
        roll_label.place(x=100, y=200)

    @classmethod
    def start(cls):
        Dice.rolling()
        if cls.roll.count(6) >= 3:
            if [cls.roll[-1], cls.roll[-2], cls.roll[-3]] == [6, 6, 6]:
                for i in range(3):
                    Dice.remove_by_index(6)

            if cls.roll == []:
                Dice.update_panel()
                return
        Dice.check_move_possibility()

    @classmethod
    def update_panel(cls):
        root.update()
        sleep(0.5)
        Dice.set(cls.chance)
        cls.roll = []

    @classmethod
    def set(cls, flag):
        flag += 1
        cls.chance = flag
        if flag == 4:
            cls.chance = flag = 0
        if colors[cls.chance][0].is_player_won():
            Dice.set(cls.chance)
        else:
            for i in range(4):
                for j in range(4):
                    colors[i][j].change_state(flag)

            next_label = tk.Label(
                ludo.get_frame(),
                text="{} turn".format(turn[flag]),
                font=(None, 20),
                width=30,
                height=3,
                borderwidth=3,
                relief=tk.SUNKEN,
            )
            next_label.place(x=100, y=100)

            roll_label = tk.Label(
                ludo.get_frame(),
                text="ROLL PLEASE",
                font=(None, 20),
                width=30,
                height=3,
                borderwidth=3,
                relief=tk.RAISED,
            )
            roll_label.place(x=100, y=200)

            img = ImageTk.PhotoImage(Image.open("./assets/trans.png"))
            image_label = tk.Label(
                ludo.get_frame(), width=100, height=100, image=img, bg=Color.CYAN
            )
            image_label.image = img
            image_label.place(x=250, y=300)

            # If it's computer's turn, make it play automatically
            if cls.chance != 0:  # Not player's turn (Green is player = 0)
                root.after(1500, cls.computer_play)

    @classmethod
    def computer_play(cls):
        """Computer makes its move automatically"""
        Dice.rolling()

        if cls.roll.count(6) >= 3:
            if len(cls.roll) >= 3 and [cls.roll[-1], cls.roll[-2], cls.roll[-3]] == [
                6,
                6,
                6,
            ]:
                for i in range(3):
                    Dice.remove_by_index(6)

            if cls.roll == []:
                Dice.update_panel()
                return

        # Check if computer can make any move
        if not Dice.check_move_possibility():
            return

        # Give computer time to "think"
        root.after(1500, cls.execute_computer_move)

    @classmethod
    def execute_computer_move(cls):
        """Execute the computer's move with AI logic"""
        if len(cls.roll) == 0:
            return

        dice_value = cls.roll[0]
        current_player = cls.chance

        # Get all valid coins that can move
        valid_coins = []
        for coin in colors[current_player]:
            if coin.can_move(dice_value):
                valid_coins.append(coin)

        if not valid_coins:
            Dice.remove()
            if len(Dice.roll) == 0:
                Dice.set(cls.chance)
            else:
                root.after(1500, cls.execute_computer_move)
            return

        # Computer AI strategy
        selected_coin = cls.choose_best_move(valid_coins, dice_value, current_player)

        # Execute the move
        selected_coin.execute_move(dice_value)

    @classmethod
    def choose_best_move(cls, valid_coins, dice_value, player_flag):
        """
        MiniMax-like evaluation: choose the move with highest score.
        Depth = 1 (only evaluate resulting state)
        """

        best_coin = None
        best_score = -9999

        for coin in valid_coins:
            score = cls.evaluate_move(coin, dice_value)
            if score > best_score:
                best_score = score
                best_coin = coin

        return best_coin

    @classmethod
    def remove(cls):
        Dice.roll.pop(0)

    @classmethod
    def remove_by_index(cls, ex):
        del cls.roll[cls.roll.index(ex)]

    @classmethod
    def update_state(cls):
        cls.append_state = True

    @classmethod
    def check_move_possibility(cls):
        check_1 = 0
        check_2 = 0
        for goti in colors[cls.chance]:
            if goti.is_at_home():
                check_1 += 1
            else:
                max_moves = len(goti.path_list) - goti.curr_index - 1
                if max_moves < cls.roll[0]:
                    check_2 += 1

        if 6 not in cls.roll:
            if check_1 == 4 or check_1 + check_2 == 4:
                Dice.update_panel()
                return False
        else:
            if check_2 == 4:
                Dice.update_panel()
                return False
        return True


def align(x, y, color, path_list, flag, is_computer=False):
    container = []
    for i in range(2):
        test = Coin(
            ludo.get_canvas(),
            x,
            y + i * 2 * Board.SQUARE_SIZE,
            color=color,
            path_list=path_list,
            flag=flag,
            is_computer=is_computer,
        )
        container.append(test)
    for i in range(2):
        test = Coin(
            ludo.get_canvas(),
            x + 2 * Board.SQUARE_SIZE,
            y + i * 2 * Board.SQUARE_SIZE,
            color=color,
            path_list=path_list,
            flag=flag,
            is_computer=is_computer,
        )
        container.append(test)

    return container


def startgame():
    player_name = players[0].get() if players[0].get() else "Player"
    turn[0] = player_name

    for i in range(4):
        for j in range(4):
            colors[i][j].set_playername(turn[i])

    start_label = tk.Label(
        ludo.get_frame(),
        text="! START ! Let's Begin with {}".format(turn[0]),
        font=(None, 20),
        width=30,
        height=3,
        borderwidth=3,
        relief=tk.SUNKEN,
    )
    start_label.place(x=100, y=100)
    top.destroy()


def create_enterpage():
    enter_label = tk.Label(
        top,
        text="Enter Your Name!",
        font=(None, 24),
        width=25,
        height=2,
        borderwidth=3,
        relief=tk.RAISED,
    )
    enter_label.place(x=50, y=30)

    info_label = tk.Label(
        top,
        text="You will play as GREEN\nComputer controls: RED, BLUE, YELLOW",
        font=(None, 14),
        width=35,
        height=3,
        borderwidth=2,
        relief=tk.SUNKEN,
        bg="#E9E9E9",
    )
    info_label.place(x=50, y=130)

    player_entry = tk.Entry(top, width=20, font=(None, 14))
    player_entry.place(x=150, y=250)
    player_entry.insert(0, "Player")
    players.append(player_entry)

    enter_button = tk.Button(
        top,
        text="START GAME",
        command=startgame,
        width=20,
        height=2,
        font=(None, 12),
        bg="#0CED2C",
    )
    enter_button.place(x=150, y=320)

    global greenimg
    greenimg = ImageTk.PhotoImage(Image.open("./assets/green2.png"))
    green_label = tk.Label(top, image=greenimg)
    green_label.place(x=230, y=420)


def on_closing():
    if tkinter.messagebox.askokcancel(
        "Quit",
        "Do you want to quit the game?",
    ):
        top.destroy()
        root.destroy()


def on_closingroot():
    if tkinter.messagebox.askokcancel("Quit", "Do you want to quit the game?"):
        root.destroy()


players = []
root = tk.Tk()
width = root.winfo_screenwidth()
height = root.winfo_screenheight()
root.geometry("{}x{}".format(width, height))
root.title("Ludo - Player vs Computer")

ludo = LudoBoard(root)
ludo.create()

turn = ["Player (Green)", "Computer (Red)", "Computer (Blue)", "Computer (Yellow)"]
position = []
colors = []

# Player is Green (flag=0, is_computer=False)
colors.append(
    align(
        2.1 * Board.SQUARE_SIZE,
        2.1 * Board.SQUARE_SIZE,
        color="green",
        path_list=path.green_path,
        flag=0,
        is_computer=False,
    )
)

# Computer players (Red, Blue, Yellow)
colors.append(
    align(
        2.1 * Board.SQUARE_SIZE,
        11.1 * Board.SQUARE_SIZE,
        color="red",
        path_list=path.red_path,
        flag=1,
        is_computer=True,
    )
)
colors.append(
    align(
        11.1 * Board.SQUARE_SIZE,
        11.1 * Board.SQUARE_SIZE,
        color="blue",
        path_list=path.blue_path,
        flag=2,
        is_computer=True,
    )
)
colors.append(
    align(
        11.1 * Board.SQUARE_SIZE,
        2.1 * Board.SQUARE_SIZE,
        color="yellow",
        path_list=path.yellow_path,
        flag=3,
        is_computer=True,
    )
)

for i in range(4):
    for j in range(4):
        colors[i][j].change_state(0)

button = tk.Button(
    ludo.get_frame(), text="ROLL", command=Dice.start, width=20, height=2
)
button.place(x=210, y=470)


welcome_msg = """ Welcome to LUDO Game """
tkinter.messagebox.showinfo("Welcome", welcome_msg)

top = tk.Toplevel(root)
top.geometry("600x600")
top.title("Player Setup")
top.protocol("WM_DELETE_WINDOW", on_closing)
root.protocol("WM_DELETE_WINDOW", on_closingroot)
create_enterpage()
root.mainloop()
