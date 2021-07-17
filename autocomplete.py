    #AutoComplete Call Wrapper (Down & Right & Left).
    def autocomplete(self):

        order3,full3 = logic.getordered(self.matrix,3)
        orderfull3 = order3 and full3
#        print ('orderfull3',orderfull3)

        order2,full2 = logic.getorderedreverse(self.matrix,2)
        orderfull2 = order2 and full2

        countzeros = 0
        for i in range(c.GRID_LEN):
            for j in range(c.GRID_LEN):
                if (self.matrix[i][j] == 0):
                    countzeros+=1
#        if (countzeros == 2):
#            print("zeroes=2 - stop")
#            return False

        lastmove = ''
        # for move in self.move_history[::-1]:
        #     if move == 'l' or move == 'r':
        #         lastmove = move
        #         break
        if len(self.move_history):
            lastmove = self.move_history[-1]
            print(" =",len(self.move_history),"@",lastmove)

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
                            moverightdown = False;
                            moveleftdown = True;
                            print(raa,"combinemove LEFT/down: ",aaa)
                            maxmovecell = aaa
                            matching = True
                            break
                        elif (aa+r0r==bb+r1r) and aaa >= maxmovecell:
                            moverightdown = True;
                            moveleftdown = False;
                            print(raa,"combinemove RIGHT/down: ",aaa)
                            maxmovecell = aaa
                            matching = True
                            break
                if matching == True:
                    break

        lmoved = False
        domoveL = False
        domoveD = False
        maxcell = 0
        if self.game_state == 'row' and not moverightdown:
            domoveL = True
        elif self.game_state == 'col':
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
        elif self.game_state == 'xxx' and not moverightdown:
            # check for same cells that touch each other
            mat = self.matrix
            for i in range(len(mat)-1):
                for j in range(len(mat[0])-1):
                    if mat[i][j] == 0:
                        continue
                    if mat[i][j] == mat[i][j+1]:
                        if mat[i][j] >= maxcell:
                            maxcell = mat[i][j]
            domoveL = True
            if orderfull3:
                print("orderfull3 -=> xxx domoveL undone, ", maxcell)
                domoveL = False

        if maxcell > maxmovecell:
            moverightdown = False
            moveleftdown = False


        if (domoveL and not orderfull3):
            lmoved = self.automove('l')
            if (lmoved):
                print("L only (row/xxx)")
                return self.isopenspaces()

        if (moveleftdown and orderfull3):# or (not moverightdown and not orderfull3):

            lmoved = self.automove('l')
            if (lmoved):
                print("L moved, ",end='')
                domoveD = True
            else:
                print("L skip")

        # if orderfull3 and full2 and not orderfull2:
        #     self.handle_back()
        #     print("orderfull2 -=> L lasttile FAIL")
        #     return self.isopenspaces()

        #right
        rmoved = False;
        #if not lmoved:
        if (moverightdown) or (not lmoved) or (not domoveD):# or not (orderfull3):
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


        #Combined all these 3 into 1
        maxmovecell2 = 0
        for raa in range(0,3,1):
            matching = False
            for aa in range(0,4,1):
                aaa = self.matrix[raa][aa]
                for bb in range(0,4,1):
                    rbb = raa+1
                    bbb = self.matrix[rbb][bb]
                    if bbb!=0 and aaa == bbb and aa != bb:
                        r0l = self.findzeroesleft(raa,aa)
                        r0r = self.findzeroesright(raa,aa)
                        r1l = self.findzeroesleft(rbb,bb)
                        r1r = self.findzeroesright(rbb,bb)
                        if (aa-r0l==bb-r1l) and aaa >= maxmovecell2:
                            #print(raa,"combinemove LEFT/down: ",aaa)
                            maxmovecell2 = aaa
                            matching = True
                            break
                        elif (aa+r0r==bb+r1r) and aaa >= maxmovecell2:
                            #print(raa,"combinemove RIGHT/down: ",aaa)
                            maxmovecell2 = aaa
                            matching = True
                            break
                if matching == True:
                    break

        if maxmovecell2 > maxmovecell and domoveD:
            domoveD = False
            print("D skipped")
            print("found L/R match = ",maxmovecell2," returning")
            #return self.isopenspaces()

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
                print("DFAIL, Nothing Happened")
                lmoved = self.automove('l')
                if (lmoved):
                    print("DFAIL -=> L moved")
                    return self.isopenspaces()
            #print("AllFail = Nothing Happened So Far")
            rmoved = self.automove('r')
            if (rmoved):
                print("AllFail Fix -=> R moved")
            lmoved = self.automove('l')
            if (lmoved):
                print("AllFail Fix -=> L moved")
            if not (lmoved | rmoved | dmoved):
                print("AllFail = Deadlock -=> Reverting Back")
                self.handle_back()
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
