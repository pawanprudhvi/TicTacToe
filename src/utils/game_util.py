from typing import List


def create_board():
    return [""]*9

def check_winner(board: List[str]):
    winning_patterns = ([0,1,2],[3,4,5],[6,7,8],
                       [0,4,8],[2,4,6],[1,4,7],[0,3,6],[2,5,8])
    for i,j,k in winning_patterns:
        if board[i] and board[i]==board[j]==board[k]:
            return board[i]
    return None