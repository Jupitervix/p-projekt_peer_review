import time

"""TODO:
Ska ha kommentar för klassen
Mer bugg test
Läsa igenom all kod
"""


# Väljer om en algoritmen eller användaren ska lösa boardet
USER = True

class Board:
    """Ett board med utsatta troll på viss koordinat.""" 
    
    def __init__(self, board_size):
        """Initialiserar boardet utifrån storleken, sparar 
        starttiden och initialiserar total tid och poäng. 
        Inga troll är utsatta vilket visas av att listan 
        med utsatt trolls position är tom."""
        self.board_size = board_size
        self.start_time = time.time()
        self.total_time = None
        self.points = 0
        self.troll_position = []

    def render(self):
        """Skriver ut det nuvarande boardet till terminalen."""
        for _ in range(self.board_size):
            print(" _", end="")
        print()
        for y in range(self.board_size):
            for x in range(self.board_size):
                print("|", end="")
                if [x,y] in self.troll_position:
                    print("*", end="")
                else:
                    print("_", end="") 
            print("|")
        print()

    def add_troll(self, coordinate):
        """Lägger till ett troll "*" vid given koordinat."""
        self.troll_position.append(coordinate)

    def remove_troll(self, coordinate):
        """Tar bort troll vid given koordinat."""
        self.troll_position.remove(coordinate)


def get_board_size(): 
    """Tar input från användaren och returnerar det som antalet 
    kolumner och rader. Om input inte kan omvandlas till tal 
    eller är utanför det godkända intervallet frågas användaren 
    igen."""
    try:
        board_size = int(input("Välj antal kolumner och rader (minst 4): ")) 
    except:
        print("Måste vara ett tal")
        board_size = get_board_size()
    if USER == True:
        if not (4 <= board_size <= 100):
            print("Antal kolumner ska vara ett tal mellan 4 och 100")
            board_size = get_board_size()
    else:
        if not (4 <= board_size <= 9):
            print("Antal kolumner ska vara ett tal mellan 4 och 9")
            board_size = get_board_size()
    return board_size


def execute_troll(board, y_coordinate):
    """Skapar troll på givna boardet. Tar antingen bort senaste
    trollet eller sätter ut ett nytt troll vid koordinat beroende 
    på return value från get_troll_position."""
    coordinate = get_troll_position(board, y_coordinate) 
    if coordinate == -1:
        board.troll_position.pop()
    else:
        board.add_troll(coordinate)
    return


def get_troll_position(board, y_coordinate):
    """Tar input från användaren och returnerar det som x-koordinat.
    Om input är "undo" så returneras -1. Om input inte kan omvandlas 
    till tal, är utanför det godkända intervallet eller är undo på 
    första raden frågas användaren igen."""
    raw_input = input(f"Välj x-koordinat på rad {y_coordinate + 1}: ")
    if raw_input == "undo":
        if y_coordinate < 1:
            print("Finns inga troll att ta bort")
            return get_troll_position(board, y_coordinate)
        return -1
    try:
        x_coordinate = int(raw_input)
    except:
        print(f"x-koordinaten ska vara ett tal mellan 1 och {board.board_size}")
        return get_troll_position(board, y_coordinate)
    if x_coordinate < 1 or x_coordinate > board.board_size:
        print(f"x-koordinaten ska vara ett tal mellan 1 och {board.board_size}")
        return get_troll_position(board, y_coordinate)      
    return [x_coordinate - 1, y_coordinate]


def valid_move(board, index):
    """Checkar om det givna trollet är godkänt placerad, dvs 
    inte på samma kolumn, rad eller diagonal som ett annat 
    troll."""
    if len(board.troll_position) <= 1:
        return True
    
    for _, prev_coordinate in enumerate(board.troll_position[:index]):
        # Kollar samma kolumn
        if board.troll_position[index][0] == prev_coordinate[0]:
            return False
        # Kollar samma rad
        if board.troll_position[index][1] == prev_coordinate[1]:
            return False
        # Kollar höger diagonal
        if (board.troll_position[index][0] + board.troll_position[index][1]) == (prev_coordinate[0] + prev_coordinate[1]):
            return False
        # Kollar vänster diagonal
        if (board.troll_position[index][0] - board.troll_position[index][1]) == (prev_coordinate[0] - prev_coordinate[1]):
            return False
    return True


def valid_board(board):
    """Checkar om alla troll har placerats korrekt."""
    for index in range(len(board.troll_position)):
        if valid_move(board, index) == False:
            return False
    return True


def calc_score(board):
    """Returnerar en poäng utifrån storleken på det angivna boardet 
    och tiden som har gått."""
    return int((board.board_size**2) * (1/board.total_time) * 100)


def update_scores_file(latest_score):
    """Sparar den givna poängen på fil i ordning av högst poäng."""
    try:
        with open("scores.txt", "r") as file:
            lines = file.readlines()
            i = 0
            while i < len(lines) and latest_score < int(lines[i]):
                i += 1
            temp = lines[i:]
            to_write = lines[:i]
            to_write.append(f"{latest_score}\n")
            to_write += temp
    except:
        print("Kunde inte läsa filen")
        exit()
    try:
        with open("scores.txt", "w") as file:
            file.writelines(to_write)
    except:
        print("Kunde inte skriva till filen")
        exit()
    return


def backtrack_algo(board, coordinate):
    """Löser givet board genom backtracking. Om en placering
    för ett troll inte är godkänt görs det om och funktionen 
    kallas med x-koordinaten till höger om förra och förra 
    y-koordinaten. Om en x-koordinat hamnar utanför boardet 
    görs förra steget om på samma sätt. Antas att funktionen 
    kallas första gången med [0,0]-koordinaten."""
    if len(board.troll_position) >= board.board_size: # Base case
        return
    if coordinate[0] >= board.board_size:
        prev_coordinate = board.troll_position[-1]
        board.troll_position.pop()
        backtrack_algo(board, [prev_coordinate[0] + 1, prev_coordinate[1]])
        return
    
    board.add_troll(coordinate)
    if valid_move(board, -1) == False:
        board.troll_position.pop()
        backtrack_algo(board, [coordinate[0] + 1, coordinate[1]])
    else:
        backtrack_algo(board, [0, coordinate[1] + 1])
    return


def winning_sequence(board):
    """Uppdaterar tiden som har gått sedan boardet skapades
    och poängen. Skriver ut resultatet i terminalen om GUI
    inte används och för användaren till fil."""
    board.total_time = time.time() - board.start_time
    board.points = calc_score(board)
    print(f"""Inga troll började bråka!
Din poäng är {board.points}""")
    if USER == True:
        update_scores_file(board.points)
    return


def main():
    """Introducerar spelet, skapar ett board med specifik 
    storlek och kallar diverse funktioner tills boardet är
    löst. Löses antingen av en algoritm eller användare. Om 
    användaren ska lösa bedes denne om x-koordinat för troll 
    "*" på var rad och boardet skrivs ut i terminalen mellan 
    varje steg. Om ett troll inte är godkänt förloras spelet 
    och programmet avslutas. Om board_size antal godkända 
    troll har placerats körs vinst-sekvensen."""

    print("""- - - - Välkommen till spelet Arga Troll! - - - -
Spelet går ut på att i ett kvadratiskt bräde placera 
ut ett troll "*" för varje rad, kolumn och diagonal. 
Godkänns positionen inte förloras spelet. Välj först
storleken på brädet och därefter position för varje
troll. Skriv "undo" istället för att välja en position
för nästa troll så ångras senaste draget. Tiden från 
att storleken på brädet har valts fram tills sista 
godkända trollet har placerats mäts och bestämmer 
tillsammans med storleken på brädet din poäng.
    
Lycka till!\n""")

    board_size = get_board_size() 
    board = Board(board_size) 

    if USER == False:
        backtrack_algo(board, [0,0])
        board.render()
    else:
        board.render()
        while len(board.troll_position) < board.board_size: 
            execute_troll(board, len(board.troll_position))
            if valid_move(board, -1) == False:
                print("Trollen såg varandra! Du förlorade...")
                exit()
            board.render()

    winning_sequence(board)


if __name__ == "__main__":
    main()