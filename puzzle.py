#!/usr/bin/env python3
# Original from https://github.com/yangshun/2048-python
#+Modified by genBTC - 5-14-2021
# added score, moves, fixed back command from needing to press twice and not updating properly
# allow arrow keys to move instead of WSAD, and numpad0 to go back instead of B

from tkinter import Frame, Label, CENTER, LEFT, RIGHT
import random
import json

import logic
import constants as c


class GameGrid(Frame):
    def __init__(self):
        Frame.__init__(self)
        self.master.title('2048')
        self.master.bind("<Key>", self.handle_key_input)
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
        #Initialize
        self.grid()
        self.grid_cells = []
        self.matrix_history = []
        self.undo_levels = 1
        self.moves = 0
        self.init_grid_gui()
        self.matrix = logic.new_game(c.GRID_LEN)
        self.game_state = 'init'
        self.update_grid_cells_gui()
        #Start
        self.mainloop()


    def init_grid_gui(self):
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


    def update_grid_cells_gui(self):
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
        moves = Label(master=self.background,text="num moves: "+str(self.moves),width=20,height=2)
        moves.grid(column=1,row=4)
        state = Label(master=self.background,text=self.game_state,width=20,height=2)
        state.grid(column=2,row=4)
        self.update_idletasks()


    def handle_key_input(self, event):
        #Input (*)
        key = event.char
        if key == "":
            #(detect arrow keys if blank char)
            key = event.keysym
        #Move (WSAD)
        if key in self.commands:
            self.matrix, done = self.commands[key](self.matrix)
            if done:
                self.handle_move()
        #Back/Undo (B)
        elif (key == c.KEY_BACK or key == c.KEY_NUMPAD_BACK):
            self.handle_back()
        #Restart/Fresh Game
        elif (key == c.KEY_RESTART):
            self.handle_restart()
        #AutoComplete (G)
        elif (key == c.KEY_GO):
            openspace = self.isopenspaces()
            while (openspace):
                openspace = self.autocomplete()
        #Save to File
        elif (key == c.KEY_OUTFILE):
            self.savegame()
        #Read from File
        elif (key == c.KEY_LOADFILE):
            self.loadgame()
        #elif (key == c.KEY_TEST):

    #initial start condition
    #def autostartcondition(self):
    #is a four there. combine.

    def handle_back(self):
        if len(self.matrix_history) > 1 and self.undo_levels == 1:
            self.matrix_history.pop()
            self.matrix = self.matrix_history[-1]
            logic.scorekeeper -= logic.last_scored
            self.game_state = logic.game_state(self.matrix)
            self.undo_levels -= 1
            self.moves -= 1
            self.update_grid_cells_gui()

    def handle_restart(self):
        self.matrix_history = []
        self.matrix = logic.new_game(c.GRID_LEN)
        logic.scorekeeper = 0
        self.game_state = 'init'
        self.undo_levels = 1
        self.moves = 0
        self.update_grid_cells_gui()

    def handle_move(self):
        # add a new random tile
        self.matrix = logic.add_tile(self.matrix)
        # record last move in undo history
        self.matrix_history.append(self.matrix)
        # calculate state
        self.game_state = logic.game_state(self.matrix)
        self.moves = len(self.matrix_history)
        # update display
        self.update_grid_cells_gui()
#        if self.game_state == 'win':
#            self.grid_cells[1][1].configure(text="You", bg=c.BACKGROUND_COLOR_CELL_EMPTY)
#            self.grid_cells[1][2].configure(text="Win!", bg=c.BACKGROUND_COLOR_CELL_EMPTY)
        if self.game_state == 'lose':
            self.grid_cells[1][1].configure(text="You", bg=c.BACKGROUND_COLOR_CELL_EMPTY)
            self.grid_cells[1][2].configure(text="Lose!", bg=c.BACKGROUND_COLOR_CELL_EMPTY)
        self.undo_levels = 1


    def isopenspaces(self):
        if self.game_state == 'yyy':
            return True
        elif self.game_state == 'xxx':
            return True
        elif self.game_state == 'row':
            return True
        elif self.game_state == 'col':
            return True
        for i in range(c.GRID_LEN):
            for j in range(c.GRID_LEN):
                if (self.matrix[i][j] == 0):
                    return True


    #AutoComplete Call Wrapper (Down & Right & Left).
    def autocomplete(self):

        #left
        lmoved = self.automove('l')
        #down
        dmoved = self.automove('d')

        # maxsquare, position = self.getmaxsquare()
        # if (position != (3,0)):
        #     print("positioned incorrectly")
        #     return False

        #right
        rmoved = False;
        if not (lmoved | dmoved):
            rmoved = self.automove('r')
            order,full = self.getordered(3)
            maxsquare, position = self.getmaxsquare()
            if rmoved and not order:
                if (position != (3,0) and full):
                    print("R2")
                    print(self.matrix)
                    self.handle_back()
                    print(self.matrix)
            dmoved = self.automove('d')
            order,full = self.getordered(3)
            maxsquare, position = self.getmaxsquare()
            if dmoved and not order:
                if (position != (3,0) and full):
                    print("D2")
                    print(self.matrix)
                    self.handle_back()
                    print(self.matrix)

        #continue?
        if not (lmoved | rmoved | dmoved):
            return False

        return self.isopenspaces()


    #AutoMove actual mover
    def automove(self, direction):
        #Allow move if:
        openspace = self.isopenspaces()
        #Make a new move
        if openspace:
            moved = False
            #call direction function
            if (direction == 'l'):
                self.matrix,moved = logic.left(self.matrix)
            elif (direction == 'r'):
                self.matrix,moved = logic.right(self.matrix)
            elif (direction == 'd'):
                self.matrix,moved = logic.down(self.matrix)
            elif (direction == 'u'):
                self.matrix,moved = logic.up(self.matrix)
            if (moved):
                self.handle_move()
            return moved
        return False


    #Write raw Game Matrix to File
    def savegame(self):
        with open('savegame.txt', 'w') as json_file:
            json.dump(self.matrix, json_file)

    #Read raw Game Matrix from File
    def loadgame(self):
        with open('savegame.txt', 'r') as json_file:
            self.matrix = json.load(json_file)
        self.update_grid_cells_gui()


    def getmaxsquare(self):
        maxsquare = 0
        position = ()
        for i in range(c.GRID_LEN):
            for j in range(c.GRID_LEN):
                if (self.matrix[i][j] > maxsquare):
                    maxsquare = self.matrix[i][j]
                    position = (i,j)
        return maxsquare, position

    def getordered(self,row):
        ordered = True
        full = True
        for j in range(c.GRID_LEN):
            if (self.matrix[row][j] == 0):
                full = False
                break
        for j in range(c.GRID_LEN-1):
            if (self.matrix[row][j] < self.matrix[row][j+1] and self.matrix[row][j] != 0):
                ordered = False
                break
        return ordered, full

#Main
game_grid = GameGrid()


#AI Goals & Priorities
#--------
# Always go down,left,right - rarely go up, only if to combine
# Dont randomly dump blocks in place without a plan ( tetris )
# Prefer keeping each row of blocks next to each other ordered in numerical order alignment
# When the ordered alignment has to continue to a 2nd row, make sure nothing happens that can interrupt the combination of the row below it
# Combine blocks with every move is ideal.
# If combine is impossible, allow 1 temporary move in order to set up a proper combine the next block
# When the next planned move is interrupted, allow 1 undo to go back and forward until the combine succeeds as planned
