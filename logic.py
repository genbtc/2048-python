#
# CS1010FC --- Programming Methodology
#
# Mission N Solutions
#
# Note that written answers are commented out to allow us to run your
# code easily while grading your problem set.

import random
import constants as c

scorekeeper = 0;
last_scored = 0;

#######
# Task 1a #
#######

# [Marking Scheme]
# Points to note:
# Matrix elements must be equal but not identical
# 1 mark for creating the correct matrix

#Fresh Gameboard
def new_game(n):
    matrix = []
    for i in range(n):
        matrix.append([0] * n)
    #start with 2 tiles
    matrix,la = add_tile(matrix)
    matrix,lb = add_tile(matrix)

    return matrix


# [Marking Scheme]
# Points to note:
# Must ensure that it is created on a zero entry
# 1 mark for creating the correct loop

def add_tile(mat):
    a = random.randint(0, len(mat)-1)
    b = random.randint(0, len(mat)-1)
    while mat[a][b] != 0:
        a = random.randint(0, len(mat)-1)
        b = random.randint(0, len(mat)-1)
    # give a 4 a 10% chance of spawning.
    x = random.choice([2, 2, 2, 2, 2, 2, 2, 2, 2, 4])
    #x = 2;
    mat[a][b] = x
    return mat, (a,b)

def game_state(mat):
    # Commented out - now it is Endless Mode
    # check for win cell
#    for i in range(len(mat)):
#        for j in range(len(mat[0])):
#            if mat[i][j] == 2048:
#                return 'win'
    # to check the left/right entries on the last row
    for k in range(len(mat)-1):
        if mat[len(mat)-1][k] == 0:
            continue
        if mat[len(mat)-1][k] == mat[len(mat)-1][k+1]:
            return 'row'
    # check up/down entries on last column
    for j in range(len(mat)-1):
        if mat[j][len(mat)-1] == 0:
            continue
        if mat[j][len(mat)-1] == mat[j+1][len(mat)-1]:
            return 'col'
    # check for same cells that touch each other
    for i in range(len(mat)-1):
        # intentionally reduced to check the row on the right and below
        for j in range(len(mat[0])-1):
            if mat[i][j] == 0:
                continue
            if mat[i][j] == mat[i+1][j]:
                return 'yyy'
                #print('yyy',mat[i][j],mat[i+1][j])
            if mat[i][j] == mat[i][j+1]:
                return 'xxx'
                #print('xxx',mat[i][j],mat[i][j+1])
    # check for any zero entries
    for i in range(len(mat)):
        for j in range(len(mat[0])):
            if mat[i][j] == 0:
                return 'open spaces'
    #gameover
    return 'lose'

###########
# Task 2a #
###########

# [Marking Scheme]
# Points to note:
# 0 marks for completely incorrect solutions
# 1 mark for solutions that show general understanding
# 2 marks for correct solutions that work for all sizes of matrices

#Manipulate Board X (reverse rows in-place)
def reverse(mat):
    new = []
    for i in range(len(mat)):
        new.append([])
        for j in range(len(mat[0])):
            new[i].append(mat[i][len(mat[0])-j-1])
    return new

###########
# Task 2b #
###########

# [Marking Scheme]
# Points to note:
# 0 marks for completely incorrect solutions
# 1 mark for solutions that show general understanding
# 2 marks for correct solutions that work for all sizes of matrices

#Manipulate Board YX (swap cols into rows)/(Rotate -90 degrees)
def transpose(mat):
    new = []
    for i in range(len(mat[0])):
        new.append([])
        for j in range(len(mat)):
            new[i].append(mat[j][i])
    return new


# The way to do movement is compress -> merge -> compress again
# Reverse/transpose if ordered wrongly will give you wrong result.
def compress(mat):
    new = []
    for i in range(c.GRID_LEN):
        new.append([0] * c.GRID_LEN)
    done = False
    for i in range(c.GRID_LEN):
        count = 0
        for j in range(c.GRID_LEN):
            if mat[i][j] != 0:
                new[i][count] = mat[i][j]
                if j != count:
                    done = True
                count += 1
    return new, done

def merge(mat, done, dryrun=False):
    this_score = 0
    for i in range(c.GRID_LEN):
        for j in range(c.GRID_LEN-1):
            if mat[i][j] == mat[i][j+1] and mat[i][j] != 0:
                mat[i][j] *= 2
                mat[i][j+1] = 0
                done = True
                this_score += mat[i][j];

    #keep score
    if not dryrun:
        global last_scored;
        global scorekeeper;
        last_scored = this_score
        scorekeeper += last_scored;

    return mat, done, last_scored

def up(game, dryrun=False):
#    print("up")
    # return matrix after shifting up
    game = transpose(game)
    game, done = compress(game)
    game, done, last_scored = merge(game, done, dryrun)
    game = compress(game)[0]
    game = transpose(game)
    return game, done, last_scored

def down(game, dryrun=False):
#    print("down")
    # return matrix after shifting down
    game = reverse(transpose(game))
    game, done = compress(game)
    game, done, last_scored = merge(game, done, dryrun)
    game = compress(game)[0]
    game = transpose(reverse(game))
    return game, done, last_scored


def left(game, dryrun=False):
#    print("left")
    # return matrix after shifting left
    game, done = compress(game)
    game, done, last_scored = merge(game, done, dryrun)
    game = compress(game)[0]
    return game, done, last_scored


def right(game, dryrun=False):
#    print("right")
    # return matrix after shifting right
    game = reverse(game)
    game, done = compress(game)
    game, done, last_scored = merge(game, done, dryrun)
    game = compress(game)[0]
    game = reverse(game)
    return game, done, last_scored

def getmaxsquare(mat):
    maxsquare = 0
    position = ()
    for i in range(c.GRID_LEN):
        for j in range(c.GRID_LEN):
            if (mat[i][j] >= maxsquare):
                maxsquare = mat[i][j]
                position = (i,j)
    return maxsquare, position

def getordered(mat,row):
    ordered = True
    full = True
    for j in range(c.GRID_LEN):
        if (mat[row][j] == 0):
            full = False
            break
    for j in range(c.GRID_LEN-1):
        if (mat[row][j] < mat[row][j+1] and mat[row][j] != 0):
            ordered = False
            break
    return ordered, full

def getorderedreverse(mat,row):
    ordered = True
    full = True
    for j in range(c.GRID_LEN):
        if (mat[row][j] == 0):
            full = False
            break
    for j in range(c.GRID_LEN-1):
        if (mat[row][j] > mat[row][j+1] and mat[row][j] != 0):
            ordered = False
            break
    return ordered, full
