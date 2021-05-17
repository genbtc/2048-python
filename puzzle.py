# Original from https://github.com/yangshun/2048-python
#+Modified by genBTC - 5-14-2021
# added score, moves, fixed back command from needing to press twice and not updating properly
# allow arrow keys to move instead of WSAD, and numpad0 to go back instead of B

from tkinter import Frame, Label, CENTER, LEFT, RIGHT
import random

import logic
import constants as c


class GameGrid(Frame):
    def __init__(self):
        Frame.__init__(self)

        self.grid()
        self.master.title('2048')
        self.master.bind("<Key>", self.key_down)

        self.commands = {
                         c.KEY_UP: logic.up,
                         c.KEY_DOWN: logic.down,
                         c.KEY_LEFT: logic.left,
                         c.KEY_RIGHT: logic.right,
                         c.KEY_ARROW_UP: logic.up,
                         c.KEY_ARROW_DOWN: logic.down,
                         c.KEY_ARROW_LEFT: logic.left,
                         c.KEY_ARROW_RIGHT: logic.right
                        }

        self.grid_cells = []
        self.matrix_history = []
        self.undo_levels = 1
        self.init_grid()
        self.matrix = logic.new_game(c.GRID_LEN)
        self.update_grid_cells()

        self.mainloop()

    def init_grid(self):
        self.background = Frame(self, bg=c.BACKGROUND_COLOR_GAME,
                                width=c.SIZE, height=c.SIZE)
        self.background.grid()

        for i in range(c.GRID_LEN):
            grid_row = []
            for j in range(c.GRID_LEN):
                cell = Frame(self.background, bg=c.BACKGROUND_COLOR_CELL_EMPTY,
                             width=c.SIZE / c.GRID_LEN,
                             height=c.SIZE / c.GRID_LEN)
                cell.grid(row=i, column=j, padx=c.GRID_PADDING,
                          pady=c.GRID_PADDING)
                t = Label(master=cell, text="",
                          bg=c.BACKGROUND_COLOR_CELL_EMPTY,
                          justify=CENTER, font=c.FONT, width=5, height=2)
                t.grid()
                grid_row.append(t)

            self.grid_cells.append(grid_row)

    def update_grid_cells(self):
        for i in range(c.GRID_LEN):
            for j in range(c.GRID_LEN):
                new_number = self.matrix[i][j]
                if new_number == 0:
                    self.grid_cells[i][j].configure(text="", bg=c.BACKGROUND_COLOR_CELL_EMPTY)
                else:
                    self.grid_cells[i][j].configure(text=str(new_number), bg=c.BACKGROUND_COLOR_DICT[new_number],
                                                    fg=c.CELL_COLOR_DICT[new_number])

        score = Label(master=self.background,text="my score: "+str(logic.scorekeeper),width=20,height=2)
        score.grid(column=0,row=4)
        moves = Label(master=self.background,text="num moves: "+str(len(self.matrix_history)),width=20,height=2)
        moves.grid(column=1,row=4)
        self.update_idletasks()


    def key_down(self, event):
        #Input
        key = event.char
        if key == "":
            #(detect arrow keys if blank char)
            key = event.keysym
        #Move
        if key in self.commands:
            self.matrix, done = self.commands[key](self.matrix)
            if done:
                self.matrix = logic.add_two(self.matrix)
                # record last move
                self.matrix_history.append(self.matrix)
                self.update_grid_cells()
                if logic.game_state(self.matrix) == 'win':
                    self.grid_cells[1][1].configure(text="You", bg=c.BACKGROUND_COLOR_CELL_EMPTY)
                    self.grid_cells[1][2].configure(text="Win!", bg=c.BACKGROUND_COLOR_CELL_EMPTY)
                if logic.game_state(self.matrix) == 'lose':
                    self.grid_cells[1][1].configure(text="You", bg=c.BACKGROUND_COLOR_CELL_EMPTY)
                    self.grid_cells[1][2].configure(text="Lose!", bg=c.BACKGROUND_COLOR_CELL_EMPTY)
            self.undo_levels = 1
        #Back/Undo
        elif (key == c.KEY_BACK or key == c.KEY_NUMPAD_BACK) and len(self.matrix_history) > 1 and self.undo_levels == 1:
            self.matrix_history.pop()
            self.matrix = self.matrix_history[-1]
            logic.scorekeeper -= logic.last_scored
            self.update_grid_cells()
            self.undo_levels -= 1
        #AutoComplete
        elif (key == c.KEY_GO):
            canmove = False;
            for i in range(c.GRID_LEN):
                for j in range(c.GRID_LEN):
                    if (self.matrix[i][j] == 0):
                        canmove = True;

            while (canmove):
                canmove = self.autocomplete()


#AutoMoves Down & Right.
    def autocomplete(self):
        canmove = False;
        for i in range(c.GRID_LEN):
            for j in range(c.GRID_LEN):
                if (self.matrix[i][j] == 0):
                    canmove = True;
        if canmove:
            dmoved = False
            self.matrix,dmoved = logic.down(self.matrix)
            if (dmoved):
                self.update_grid_cells()
                self.matrix = logic.add_two(self.matrix)
                self.matrix_history.append(self.matrix)
                self.update_grid_cells()
                print ("down moved");
            else:
                print ("down can't");

        canmove = False;
        for i in range(c.GRID_LEN):
            for j in range(c.GRID_LEN):
                if (self.matrix[i][j] == 0):
                    canmove = True;
        if canmove:
            rmoved = False
            self.matrix,rmoved = logic.right(self.matrix)
            if (rmoved):
                self.update_grid_cells()
                self.matrix = logic.add_two(self.matrix)
                self.matrix_history.append(self.matrix)
                self.update_grid_cells()
                print ("right moved");
            else:
                print ("right can't");

        moved = dmoved & rmoved
        if not moved:
            return False;

        canmove = False;
        for i in range(c.GRID_LEN):
            for j in range(c.GRID_LEN):
                if (self.matrix[i][j] == 0):
                    canmove = True;
        return canmove;




#Main
game_grid = GameGrid()


#AI Goals
#--------
# Always go down,left,right - rarely go up, only if to combine
# Dont randomly dump blocks in place without a plan ( tetris )
# Combine blocks with every move is ideal.
# If combine is impossible, allow 1 temporary move in order to set up a proper combine the next block
# When the next planned move is interrupted, allow 1 undo to go back and forward until the combine succeeds as planned
# Prefer keeping each row of blocks next to each other ordered in numerical order alignment
# When the ordered alignment has to continue to a 2nd row, make sure nothing happens that can interrupt the combination of the row below it
