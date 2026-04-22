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

def gen():
    return random.randint(0, c.GRID_LEN - 1)

class GameGrid(Frame):
    def __init__(self):
        Frame.__init__(self)
        self.master.title('2048')
        self.master.bind("<Key>", self.key_down)

        self.commands = {
            c.KEY_UP: logic.up,
            c.KEY_DOWN: logic.down,
            c.KEY_LEFT: logic.left,
            c.KEY_RIGHT: logic.right,
            c.KEY_UP_ALT1: logic.up,
            c.KEY_DOWN_ALT1: logic.down,
            c.KEY_LEFT_ALT1: logic.left,
            c.KEY_RIGHT_ALT1: logic.right,
            c.KEY_UP_ALT2: logic.up,
            c.KEY_DOWN_ALT2: logic.down,
            c.KEY_LEFT_ALT2: logic.left,
            c.KEY_RIGHT_ALT2: logic.right,
        }

        self.grid_cells = []
        self.matrix_history = []
        self.move_history = []
        self.undo_levels = 1
        self.undo_count = 0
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

        #Initialize
        self.grid()

    def init_grid_gui(self):
        self.background = Frame(self, bg=c.BACKGROUND_COLOR_GAME,width=c.SIZE, height=c.SIZE)
        self.background.grid()

        for i in range(c.GRID_LEN):
            grid_row = []
            for j in range(c.GRID_LEN):

                cell = Frame(
                    background,
                    bg=c.BACKGROUND_COLOR_CELL_EMPTY,
                    width=c.SIZE / c.GRID_LEN,
                    height=c.SIZE / c.GRID_LEN
                )
                cell.grid(
                    row=i,
                    column=j,
                    padx=c.GRID_PADDING,
                    pady=c.GRID_PADDING
                )
                t = Label(
                    master=cell,
                    text="",
                    bg=c.BACKGROUND_COLOR_CELL_EMPTY,
                    justify=CENTER,
                    font=c.FONT,
                    width=5,
                    height=2)
                t.grid()
                grid_row.append(t)
            self.grid_cells.append(grid_row)


    def update_grid_cells_gui(self):
        for i in range(c.GRID_LEN):
            for j in range(c.GRID_LEN):
                new_number = self.matrix[i][j]
                if new_number == 0:
                    self.grid_cells[i][j].configure(text="",bg=c.BACKGROUND_COLOR_CELL_EMPTY)
                else:
<<<<<<< HEAD
                    self.grid_cells[i][j].configure(
                        text=str(new_number),
                        bg=c.BACKGROUND_COLOR_DICT[new_number],
                        fg=c.CELL_COLOR_DICT[new_number]
                    )

        score = Label(master=self.background,text="my score: "+str(logic.scorekeeper),width=20,height=2)
        score.grid(column=0,row=4)
        moves = Label(master=self.background,text="num moves: "+str(self.moves),width=20,height=2)
        moves.grid(column=1,row=4)
        state = Label(master=self.background,text=self.game_state,width=20,height=2)
        state.grid(column=2,row=4)
        self.update_idletasks()


    def key_down(self, event):
        key = event.keysym
        print(event)
        if key == c.KEY_QUIT: exit()
        if key == c.KEY_BACK and len(self.history_matrixs) > 1:
            self.matrix = self.history_matrixs.pop()
            self.update_grid_cells()
            print('back on step total step:', len(self.history_matrixs))
        elif key in self.commands:
            self.matrix, done = self.commands[key](self.matrix)
            if done:
                self.handle_move()
                #TODO Convert Key to direction (or just convert to use
                #self.move_history.append(direction)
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
        #Temporary admin mode for Testing
        elif (key == c.KEY_TEST):
            self.undo_levels = 999
            for q in self.matrix_history:
                print(q)

    def handle_back(self):
        if len(self.matrix_history) > 1 and self.undo_levels >= 1:
            if len(self.move_history):
                self.move_history.pop()
            self.matrix_history.pop()
            self.matrix = self.matrix_history[-1]
            logic.scorekeeper -= logic.last_scored
            logic.last_scored = 0
            self.game_state = logic.game_state(self.matrix)
            self.undo_levels -= 1
            self.undo_count += 1
            print("Undo Count:",self.undo_count)
            self.moves -= 1
            self.update_grid_cells_gui()

    def handle_restart(self):
        self.move_history = []
        self.matrix_history = []
        self.matrix = logic.new_game(c.GRID_LEN)
        self.matrix_history.append(self.matrix)
        logic.scorekeeper = 0
        logic.last_scored = 0
        self.game_state = 'init'
        self.undo_levels = 1
        self.undo_count = 0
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
        if self.game_state == 'lose':
            self.grid_cells[1][1].configure(text="You", bg=c.BACKGROUND_COLOR_CELL_EMPTY)
            self.grid_cells[1][2].configure(text="Lose!", bg=c.BACKGROUND_COLOR_CELL_EMPTY)
            for q in self.matrix_history:
                print(q)
            print(self.move_history)
        self.undo_levels += 1

    #AutoMove actual mover
    def automove(self, direction):
        #Allow move if:
        moved = False
        last_scored = 0
        if self.isopenspaces():
        #Make a new move
            #call direction function
            if (direction == 'l'):
                self.matrix,moved, last_scored = logic.left(self.matrix)
            elif (direction == 'r'):
                self.matrix,moved, last_scored = logic.right(self.matrix)
            elif (direction == 'd'):
                self.matrix,moved, last_scored = logic.down(self.matrix)
            elif (direction == 'u'):
                self.matrix,moved, last_scored = logic.up(self.matrix)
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
        self.game_state = logic.game_state(self.matrix)
        self.update_grid_cells_gui()


    #AutoComplete Call Wrapper (Down & Right & Left).
    def autocomplete(self):
        order3,full3 = logic.getordered(self.matrix,3)
        orderfull3 = order3 and full3
        attemptorder3 = not orderfull3

        order2,full2 = logic.getorderedreverse(self.matrix,2)
        orderfull2 = order2 and full2


# TODO INCOMPLETE:
        zerozeroesmandatorydoublecombine =  False
        countzeros = self.countzeros()
        if (countzeros == 0):
            zerozeroesmandatorydoublecombine = True
            mat = self.matrix
            mat ,moved, last_scored = logic.down(mat)
            if (moved):
                print("No zeroes left, doing D mandatory if possible")
                dmoved = self.automove('d')
                return True
            mat ,moved, last_scored = logic.left(mat)
            if (moved):
                print("No zeroes left, doing L out of desperation")
                dmoved = self.automove('l')
                return True


        moveleftdown = False
        moverightdown = False
        lmoved = False
        rmoved = False
        dmoved = False
        failD = False
        domoveL = False
        domoveD = False
        maxcell = 0
        if self.game_state == 'col':
            domoveD = True
        elif self.game_state == 'yyy':
            # check for same cells that touch each other
            mat = self.matrix
            for i in range(len(mat)-1):
                for j in range(len(mat[0])-1):
                    if mat[i][j] == 0:
                        continue
                    if mat[i][j] == mat[i+1][j]:
                        if mat[i][j] >= maxcell:
                            maxcell = mat[i][j]
            domoveD = True
        elif self.game_state == 'row':
            domoveL = True


        if (attemptorder3 or domoveL):
            lmoved = self.automove('l')
            if (lmoved):
                print("L moved, ",end='')
                domoveD = True
                domoveL = False
            else:
                print("L skip")

            #down
            failD = False
            maxsquare, (x,y) = logic.getmaxsquare(self.matrix)
            for i in range(c.GRID_LEN):
                for j in range(y):
                    if self.matrix[i][j]!=0:
                        domoveD = False
                        failD = True
                        print("(D preFAIL)")
                        break
                if failD == True:
                    break
            dmoved = False
            if (domoveD):
                dmoved = self.automove('d')
                if (dmoved):
                    maxsquare, (x,y) = logic.getmaxsquare(self.matrix)
                    if (self.lasttile[0] == x and self.lasttile[1] < y):
                        self.handle_back()
                        print("(D lasttile FAIL)")
                        return True
                    order3,full3 = logic.getordered(self.matrix,3)
                    if not order3:
                        self.handle_back()
                        print("(D OrderFAIL3)")
                        return True
                    print("D moved")
                else:
                    print("(D try+FAIL)")

        #Combined all these 3 into 1
        moverightdown = False;
        moveleftdown = False;
        maxmovecell = 0
        for raa in range(0,3,1):
            matching = False
            for aa in range(0,4,1):
                aaa = self.matrix[raa][aa]
                for bb in range(0,4,1):
                    rbb = raa+1
                    bbb = self.matrix[rbb][bb]
                    if aaa == bbb and bbb!=0:# and bbb!=2:
                        r0l = self.findzeroesleft(raa,aa)
                        r0r = self.findzeroesright(raa,aa)
                        r1l = self.findzeroesleft(rbb,bb)
                        r1r = self.findzeroesright(rbb,bb)
                        if (aa-r0l==bb-r1l) and aaa >= maxmovecell:
                            if (aa == bb):
                                print(raa, "just move DOWN: ", aaa)
                                domoveD = True
                                if (aaa > maxmovecell):
                                    moverightdown = False;
                                    moveleftdown = False;
                                maxmovecell = aaa
                                matching = True
                                break
                            moverightdown = False;
                            moveleftdown = True;
                            print(raa,"combinemove LEFT/down: ",aaa)
                            maxmovecell = aaa
                            matching = True
                            break
                        elif (aa+r0r==bb+r1r) and aaa >= maxmovecell:
                            if (aa == bb):
                                print(raa, "just move DOWN: ", aaa)
                                domoveD = True
                                if (aaa > maxmovecell):
                                    moverightdown = False;
                                    moveleftdown = False;
                                maxmovecell = aaa
                                matching = True
                                break
                            moverightdown = True;
                            moveleftdown = False;
                            print(raa,"combinemove RIGHT/down: ",aaa)
                            maxmovecell = aaa
                            matching = True
                            break
                if matching == True:
                    break

        if self.game_state == 'xxx' and not moverightdown:
            mat = self.matrix
            foundcombine = False
            foundloc = -1
            foundnum = -1
            #scan for double-combine-below
            for i in range(len(mat)):
                for j in range(len(mat[0])-1):
                    if orderfull3 and i==3 and foundcombine and j == foundloc and (mat[i][j] == foundnum*2):
                        print("FoundCombine =", foundnum, "*2, @ j", foundloc)
                        moveleftdown = True;
                    if mat[i][j] == mat[i][j+1] and mat[i][j] != 0:
                        foundcombine = True
                        foundloc = j
                        foundnum = mat[i][j]
                        break
            # check for same cells that touch each other
            for i in range(len(mat)-1):
                for j in range(len(mat[0])-1):
                    if mat[i][j] == 0:
                        continue
                    if mat[i][j] == mat[i][j+1]:
                        if mat[i][j] >= maxcell:
                            maxcell = mat[i][j]

            if orderfull3 and not foundcombine :
                print("orderfull3 -=> xxx domoveL undone, ", maxcell)
                domoveL = False
            else:
                domoveL = True


        if (domoveL and attemptorder3):
            lmoved = self.automove('l')
            if (lmoved):
                print("L only (row/xxx)")
                return self.isopenspaces()

        if (moveleftdown and orderfull3):
            lmoved = self.automove('l')
            if (lmoved):
                print("L moved, ",end='')
                domoveD = True
            else:
                print("L skip")



        #right
        rmoved = False;
#        if (moverightdown) or (not lmoved) or (not domoveD):
#Changed this when added the "justmovedown"
        if (moverightdown) or ((not lmoved) and (not domoveD)):
            rmoved = self.automove('r')
            if (rmoved):
                #Prevent junk from popping up in prime bottom left corner real estate
                #order,full = logic.getordered(self.matrix,3)
                maxsquare, (x,y) = logic.getmaxsquare(self.matrix)
                #if any columns less than maxsquare exist:
                # the next down move cannot work, back out of this...
                if (self.lasttile[0] == x and self.lasttile[1] < y):
                    self.handle_back()
                    print("R lasttile FAIL")
                    return True
                print("R moved, ",end='')
                domoveD = True


        #down
        failD = False
        maxsquare, (x,y) = logic.getmaxsquare(self.matrix)
        for i in range(c.GRID_LEN):
            for j in range(y):
                if self.matrix[i][j]!=0:
                    domoveD = False
                    failD = True
                    print("(D preFAIL)")
                    break
            if failD == True:
                break
        dmoved = False
        if (domoveD):
            dmoved = self.automove('d')
            if (dmoved):
                maxsquare, (x,y) = logic.getmaxsquare(self.matrix)
                if (self.lasttile[0] == x and self.lasttile[1] < y):
                    self.handle_back()
                    print("(D lasttile FAIL)")
                    return True
                order3,full3 = logic.getordered(self.matrix,3)
                if not order3:
                    self.handle_back()
                    print("(D OrderFAIL3)")
                    return True
                print("D moved")
            else:
                print("(D try+FAIL)")


        #continue?
        if not (lmoved | rmoved | dmoved):
            if (failD):
                print("DFAIL (Nothing Happened)")
                lmoved = self.automove('l')
                if (lmoved):
                    print("DFAILFix -=> L moved")
                    return self.isopenspaces()
            print("AllFail (Nothing Happened) ",end='')
            rmoved = self.automove('r')
            if (rmoved):
                #Prevent junk from popping up in prime bottom left corner real estate
                #order,full = logic.getordered(self.matrix,3)
                maxsquare, (x,y) = logic.getmaxsquare(self.matrix)
                #if any columns less than maxsquare exist:
                # the next down move cannot work, back out of this...
                if (self.lasttile[0] == x and self.lasttile[1] < y):
                    self.handle_back()
                    print("R lasttile FAIL")
                    return True
                print("FailFix -=> R moved")
            else:
                print("AllFail -=> L skip")
                self.handle_back()
                print("Reverting")
                return True

            # lmoved = self.automove('l')
            # if (lmoved):
            #     print("AllFail Fix -=> L moved")
            # if not (lmoved | rmoved | dmoved):
            #     print("AllFail = Deadlock -=> Reverting Back")
            #     self.handle_back()
            #TODO: maybe try up?

        order0,full0 = logic.getordered(self.matrix,0)
        order1,full1 = logic.getordered(self.matrix,1)
        order2,full2 = logic.getordered(self.matrix,2)
        order3,full3 = logic.getordered(self.matrix,3)
        if not (order2 or order3):# and (order0 or order1):
            print("OrderFail: ",order0,order1,order2,order3)
            print(self.move_history)
            for q in self.matrix_history:
                print(q)
            return False

        return self.isopenspaces()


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

    def countzeros(self):
        countzeros = 0
        for i in range(c.GRID_LEN):
            for j in range(c.GRID_LEN):
                if (self.matrix[i][j] == 0):
                    countzeros+=1
        return countzeros

    def findzeroesright(self,row,y):
        rowzeroes = 0
        for yy in range(0,4,1):
            if yy <= y:
                continue
            if self.matrix[row][yy]==0:
                rowzeroes+=1
        return rowzeroes

    def findzeroesleft(self,row,y):
        rowzeroes = 0
        for yy in range(0,4,1):
            if yy >= y:
                continue
            if self.matrix[row][yy]==0:
                rowzeroes+=1
        return rowzeroes

#Main
game_grid = GameGrid()


#AI Goals & Priorities
#--------
# Always go down,left,right - rarely go up, only if to combine
# Dont randomly dump blocks in place without a plan ( no tetris )
# Prefer keeping each row of blocks next to each other ordered in numerical order alignment
# When the ordered alignment has to continue to a 2nd row, make sure nothing happens that can interrupt the combination of the row below it
# After maxsquare>=512, take on the more careful strategy of only matching to the smallest 4th row block, (4x4y)
# Combine blocks with every move is ideal.
# If combine is impossible, allow 1 temporary move in order to set up a proper combine the next block
# When the next planned move is interrupted, allow 1 undo to go back and forward until the combine succeeds as planned

# FILL BOTTOM ROW 3 L->R in order
#  (down,left,down,left)
#   Get to a certain point before moving on.
#    (Likely 256,128,64,32 )
# FILL ROW 2 R->L reverse order
#  prioritize combining down to row3
