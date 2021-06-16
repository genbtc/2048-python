#!/usr/bin/env python3
# Original from https://github.com/yangshun/2048-python
#+Modified by genBTC - 5-14-2021 , 6-13-2021
# added score, moves, fixed back command from needing to press twice and not updating properly
# allow arrow keys to move instead of WSAD, and numpad0 to go back instead of B
# handle restart with R key
# start autosolve AI with G key
# save to and load game board from file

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
        self.move_history = []
        self.undo_levels = 1
        self.moves = 0
        self.init_grid_gui()
        self.matrix = logic.new_game(c.GRID_LEN)
        self.matrix_history.append(self.matrix)
        self.game_state = 'init'
        self.update_grid_cells_gui()
        self.undidmove = 0
        self.undidmovesrepeated = 0
        self.lasttile = (0,0)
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
                self.move_history.append(direction)
        #Back/Undo (B)
        elif (key == c.KEY_BACK or key == c.KEY_NUMPAD_BACK):
            self.handle_back()
        #Restart/Fresh Game
        elif (key == c.KEY_RESTART):
            self.handle_restart()
        #AutoComplete (G)
        elif (key == c.KEY_GO):
            #lmoved = self.automove('l')
            #dmoved = self.automove('d')
            openspace = self.isopenspaces()
            #while (openspace):
            if (openspace):
                openspace = self.autocomplete()
        #Save to File
        elif (key == c.KEY_OUTFILE):
            self.savegame()
        #Read from File
        elif (key == c.KEY_LOADFILE):
            self.loadgame()
        #elif (key == c.KEY_TEST):


    def handle_back(self):
        if len(self.matrix_history) >= 1 and self.undo_levels == 1:
            self.matrix_history.pop()
            self.matrix = self.matrix_history[-1]
            logic.scorekeeper -= logic.last_scored
            logic.last_scored = 0
            self.game_state = logic.game_state(self.matrix)
            self.undo_levels -= 1
            self.moves -= 1
            self.update_grid_cells_gui()

    def handle_restart(self):
        self.matrix_history = []
        self.matrix = logic.new_game(c.GRID_LEN)
        self.matrix_history.append(self.matrix)
        logic.scorekeeper = 0
        logic.last_scored = 0
        self.game_state = 'init'
        self.undo_levels = 1
        self.moves = 0
        self.undidmove = 0
        self.undidmovesrepeated = 0
        self.update_grid_cells_gui()

    def handle_move(self):
        # add a new random tile
        self.matrix, self.lasttile = logic.add_tile(self.matrix)
        #print(self.lasttile)
        # record last state in undo history
        self.matrix_history.append(self.matrix)
        # calculate new state
        self.game_state = logic.game_state(self.matrix)
        self.moves = len(self.matrix_history) - 1
        # update display
        self.update_grid_cells_gui()
#        if self.game_state == 'win':
#            self.grid_cells[1][1].configure(text="You", bg=c.BACKGROUND_COLOR_CELL_EMPTY)
#            self.grid_cells[1][2].configure(text="Win!", bg=c.BACKGROUND_COLOR_CELL_EMPTY)
        if self.game_state == 'lose':
            self.grid_cells[1][1].configure(text="You", bg=c.BACKGROUND_COLOR_CELL_EMPTY)
            self.grid_cells[1][2].configure(text="Lose!", bg=c.BACKGROUND_COLOR_CELL_EMPTY)
            #self.handle_restart()
            for q in self.matrix_history:
                print(q)
            print(self.move_history)
        self.undo_levels = 1


    def isopenspaces(self):
        if self.game_state == 'row':
            return True
        elif self.game_state == 'col':
            return True
        elif self.game_state == 'yyy':
            return True
        elif self.game_state == 'xxx':
            return True
        for i in range(c.GRID_LEN):
            for j in range(c.GRID_LEN):
                if (self.matrix[i][j] == 0):
                    return True


    #AutoComplete Call Wrapper (Down & Right & Left).
    def autocomplete(self):

        countzeros = 0
        for i in range(c.GRID_LEN):
            for j in range(c.GRID_LEN):
                if (self.matrix[i][j] == 0):
                    countzeros+=1

        lastmove = ''
        for move in self.move_history[::-1]:
            if move == 'l' or move == 'r':
                lastmove = move
                break


        moverightdown = False;
        row0zeroes = 0
        for aa in self.matrix[0]:
            if aa==0:
                row0zeroes+=1
        row1zeroes = 0
        for bb in self.matrix[1]:
            if bb==0:
                row1zeroes+=1
        matching = False
        for aa in range(0,4,1):
            aaa = self.matrix[0][aa]
            for bb in range(0,4,1):
                bbb = self.matrix[1][bb]
                if bbb!=0 and aaa == bbb:
                    #print("1combine moverightdownLEFT: ",aaa, lastmove,moverightdown)
                    if (aa-row0zeroes==bb-row1zeroes) and lastmove!='l':
                        moverightdown = False;
                        print("1combine moverightdownLEFT: ",aaa)
                        matching = True
                        break
                    elif (aa+row0zeroes==bb+row1zeroes) and lastmove!='r':
                        moverightdown = True;
                        print("1combine moverightdownRIGHT: ",aaa)
                        matching = True
                        break
            if matching == True:
                break

        #moverightdown = False
        row1zeroes = 0
        for bb in self.matrix[1]:
            if bb==0:
                row1zeroes+=1
        row2zeroes = 0
        for cc in self.matrix[2]:
            if cc==0:
                row2zeroes+=1
        matching = False
        for bb in range(0,4,1):
            bbb = self.matrix[1][bb]
            for cc in range(0,4,1):
                ccc = self.matrix[2][cc]
                if ccc!=0 and bbb == ccc:
                    #print("2combine moverightdownLEFT: ",bbb, lastmove,moverightdown)
                    if (bb-row1zeroes==cc-row2zeroes) and lastmove!='l':
                        moverightdown = False;
                        print("2combine moverightdownLEFT: ",bbb)
                        matching = True
                        break
                    elif (bb+row1zeroes==cc+row2zeroes) and lastmove!='r':
                        moverightdown = True;
                        print("2combine moverightdownRIGHT: ",bbb)
                        matching = True
                        break
            if matching == True:
                break


        #moverightdown = False;
        row2zeroes = 0
        for cc in self.matrix[2]:
            if cc==0:
                row2zeroes+=1
        row3zeroes = 0
        for dd in self.matrix[3]:
            if dd==0:
                row3zeroes+=1
        matching = False
        for cc in range(0,4,1):
            ccc = self.matrix[2][cc]
            #print(ccc)
            for dd in range(0,4,1):
                ddd = self.matrix[3][dd]
                #print(ddd)
                if ddd!=0 and ccc == ddd:
                    #print("3combine moverightdownLEFT: ",ccc, lastmove,moverightdown)
                    if (cc-row2zeroes==dd-row3zeroes) and lastmove!='l':
                        moverightdown = False;
                        print("3combine moverightdownLEFT: ",ccc)
                        matching = True
                        break
                    elif (cc+row2zeroes==dd+row3zeroes) and lastmove!='r':
                        moverightdown = True;
                        print("3combine moverightdownRIGHT: ",ccc)
                        matching = True
                        break
            if matching == True:
                break



        lmoved = False
        doDmove = False
        if self.game_state == 'row' and not moverightdown:
            lmoved = self.automove('l')
        elif self.game_state == 'col':
            doDmove = True
        elif self.game_state == 'yyy':
            doDmove = True
        elif self.game_state == 'xxx' and not moverightdown:
            lmoved = self.automove('l')

        if (lmoved):
            print("L only")
            return self.isopenspaces()


        if not moverightdown and not lmoved and lastmove!='l':
            lmoved = self.automove('l')
            if (lmoved):
                print("L moved, D next")
                doDmove = True
            else:
                print("L skip")

        #right
        rmoved = False;
        #if not lmoved:
        if moverightdown or not (lmoved) or not (doDmove):
            rmoved = self.automove('r')
            #Prevent junk from popping up in prime bottom left corner real estate
            #order,full = logic.getordered(self.matrix,3)
            maxsquare, (x,y) = logic.getmaxsquare(self.matrix)
            if rmoved and (self.lasttile[0] == x and self.lasttile[1] < y):
                self.handle_back()
                print("R lasttile fail")
                return True

            #if any columns less than maxsquare exist:
            # the next down move cannot work, back out of this...
#            fail = False
#            doDmove = False
#            if rmoved and fail:
#                self.handle_back()
#            else:
            doDmove = True


#        if (countzeros == 4):
#            print("zeroes=4 - stop")
#            return False



        #down
        dmoved = False
        if (doDmove):
            dmoved = self.automove('d')
        maxsquare, (x,y) = logic.getmaxsquare(self.matrix)
        fail = False
        if x==3 and y>=1 and self.matrix[3][y] != self.matrix[3][y-1]:
            for i in range(c.GRID_LEN):
                for j in range(y):
                    if self.matrix[i][j]!=0:
                        fail = True
                        print("D fail")
        if dmoved and fail:
            if (self.undidmove == self.moves):
                self.undidmovesrepeated += 1
                if (self.undidmovesrepeated > 8):
                    print("D1",self.moves)
                    for q in self.matrix_history:
                        print(q)
                    self.game_state = "D1F"
                    return self.isopenspaces()

            self.undidmove = self.moves
            self.handle_back()


        #continue?
        if not (lmoved | rmoved | dmoved):
            #nothing happened
            #TODO: maybe try up?
            return False

        order0,full0 = logic.getordered(self.matrix,0)
        order1,full1 = logic.getordered(self.matrix,1)
        order2,full2 = logic.getordered(self.matrix,2)
        order3,full3 = logic.getordered(self.matrix,3)
        if not (order2 or order3):# and (order0 or order1):
            print("OrderFail: ",order0,order1,order2,order3)
            return False

        return self.isopenspaces()


    #AutoMove actual mover
    def automove(self, direction):
        #Allow move if:
        moved = False
        if self.isopenspaces():
        #Make a new move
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
                self.move_history.append(direction)
        return moved

    #Write raw Game Matrix to File
    def savegame(self):
        with open('savegame.txt', 'w') as json_file:
            json.dump(self.matrix, json_file)

    #Read raw Game Matrix from File
    def loadgame(self):
        self.handle_restart()
        with open('savegame.txt', 'r') as json_file:
            self.matrix = json.load(json_file)
        self.matrix_history = []
        self.matrix_history.append(self.matrix)
        self.update_grid_cells_gui()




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
