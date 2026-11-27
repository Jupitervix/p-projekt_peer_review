import sys
import time
import tkinter as tk

"""TODO:
Kika på att alla funktioner har tydlig uppgift
Designa allt snyggt
Mer bugg test
Läsa igenom all kod
"""


# Väljer om en algoritmen eller användaren ska lösa boardet när terminalvisningen körs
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
    trollet eller sätter ut ett nyt troll vid koordinat beroende 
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


def winning_sequence(board, gui_flag, user):
    """Uppdaterar tiden som har gått sedan boardet skapades
    och poängen. Skriver ut resultatet i terminalen om GUI
    inte används och för användaren till fil."""
    board.total_time = time.time() - board.start_time
    board.points = calc_score(board)
    if gui_flag == None:
        print(f"""Inga troll började bråka!
Din poäng är {board.points}""")
    if user == True:
        update_scores_file(board.points)
    return


def create_troll_for_board_gui(board, gui):
    """Skapar buttons för gui:n som symboliserar troll för 
    varje position på det givna boardet."""
    for y in range(board.board_size):
        for x in range(board.board_size):
            ButtonTroll([x,y], board, gui)
    return


def convey_change_gui(board, gui, user):
    """Om något troll för gui-boardet inte är godkändt 
    skrivs det ut, om board_size antal troll är godkända 
    körs vinst-funktionen och resultatet förmedlas."""
    board_status = valid_board(board)
    if board_status == True:
        gui.end_text.config(text="")
    else:
        gui.end_text.config(text="Trollen såg varandra...")
    if board_status == True and (len(board.troll_position) >= board.board_size):
        winning_sequence(board, "-g", user)
        gui.end_text.config(text=f"""Inga troll började bråka! Din poäng är {board.points}.""")
    return


class ButtonTroll:
    """En ruta på gui:ts board. Korresponderar till viss 
    koordinat och skapas board_size*board_size antal objekt
    av denna klass."""

    def __init__(self, coordinates, board, gui):
        """Intialiserar en button på den givna koordinaten
        på det givna boardet. Button är tom för att visa 
        att inget troll "*" finns på den koordinaten."""
        self.gui = gui
        self.which_board = board
        self.which_coords = coordinates
        self.curr_img = "*" if self.which_coords in self.which_board.troll_position else "" #Ha med elementen från listan så att om jag skapar denna efteråt för att matcha en lista fylls den med rätt?
        self.btn = tk.Button(
            master=gui.frm_board,
            width=2,
            height=2,
            text=self.curr_img,
            command=lambda: self.change_troll(),
        )
        self.btn.grid(row=self.which_coords[0], column=self.which_coords[1])

    def change_troll(self):
        """Ändrar om ett troll finns eller inte för denna 
        button."""
        if self.curr_img == "":
            self.curr_img = "*"
            self.which_board.add_troll(self.which_coords)
        else:
            self.curr_img = ""
            self.which_board.remove_troll(self.which_coords)
        convey_change_gui(self.which_board, self.gui, True)
        self.btn.config(text=self.curr_img)
        return

        
class GuiView:
    """Fönstret för programmet. Majoriteten av fönstret 
    är statisk."""

    def __init__(self):
        """Skapar start-, mitt- och sluttext samt textruta 
        och knapp för att ange antal rader och kolumner
        för boardet."""
        self.board = None

        welcome_text = """Välkommen till spelet Arga Troll!\n
Spelet går ut på att i ett kvadratiskt bräde placera ut ett troll "*" för varje rad, kolumn och diagonal. Välj först storleken på brädet och placera därefter ut troll. Tiden från att storleken på brädet har valts fram tills sista godkända trollet har placerats mäts och bestämmer tillsammans med storleken på brädet din poäng.\n
Lycka till!\n"""

        self.start_text = tk.Message(text=welcome_text, justify="center")
        self.start_text.grid(row=0)

        self.error_text = tk.Label(text="")
        self.error_text.grid(row=2)
        
        self.frm_board = tk.Frame()

        self.end_text = tk.Label(text="")
        self.end_text.grid(row=4)

        self.frm_get_board_size = tk.Frame(relief=tk.SUNKEN, bd=2)
        self.frm_get_board_size.grid(row=1, column=0, sticky="w")

        self.frm_algo_solve = tk.Frame(relief=tk.RAISED, bd=3)
        self.frm_algo_solve.grid(row=1, column=0, sticky="e")

        self.frm_scores = tk.Frame()
        self.frm_scores.grid(row=0, column=1, sticky="n")
    
        self.btn_get_board_size = tk.Button(master=self.frm_get_board_size, text="Skapa board")
        self.btn_get_board_size.bind("<Button-1>", self.submit)
        self.btn_get_board_size.grid(row=0, column=0)
        self.etr_get_board_size = tk.Entry(master=self.frm_get_board_size, justify="center", width=3)
        self.etr_get_board_size.grid(row=0, column=1)

        self.btn_algo_solve = tk.Button(master=self.frm_algo_solve, text="Lös med algoritm")
        self.btn_algo_solve.bind("<Button-1>", self.algo_solve)
        self.btn_algo_solve.grid()

        self.btn_scores = tk.Button(master=self.frm_scores, text="Visa highscore")
        self.btn_scores.bind("<Button-1>", self.show_scores)
        self.btn_scores.grid(row=0)

        self.txt_scores = tk.Text(master=self.frm_scores, width=15, height=10)
        self.txt_scores.grid()
    
        self.frm_board.grid(row=3)

    def submit(self, event):
        """Tar värdet från etr_get_board_size vid 
        event och försöker skapa ett board. Finns äldre 
        buttons eller error text raderas de först. Är 
        input inte ett tal mellan 4 och 10 ändras error 
        text för att förmedla det."""
        for old_troll in self.frm_board.winfo_children():
            old_troll.destroy()
        self.error_text.config(text="")
        try: 
            board_size = int(self.etr_get_board_size.get())
        except:
            self.error_text.config(text="Välj ett tal mellan 4 och 10")
            return
        if not (4 <= board_size <= 10):
            self.error_text.config(text="Välj ett tal mellan 4 och 10")
            return
        self.board = Board(board_size)
        create_troll_for_board_gui(self.board, self)
        return

    def algo_solve(self, event):
        """Löser boardet med backtracking algoritmen. Om
        ett board inte finns bedes användaren skapa ett
        först."""
        if len(self.frm_board.winfo_children()) == 0:
            self.error_text.config(text="Skapa ett board")
        else:
            backtrack_algo(self.board, [0,0])
            create_troll_for_board_gui(self.board, self)
            convey_change_gui(self.board, self, False)
        return

    def show_scores(self, event):
        """Försöker visa de 10 högsta poängen i scores.txt."""
        self.txt_scores.delete(1.0, tk.END)
        try:
            with open("sccores.txt", "r") as file:
                scores = file.readlines()
                for word in scores[:10]:
                    self.txt_scores.insert(tk.END, word)
        except:
            self.txt_scores.insert(tk.END, "Kunde inte läsa filen")
        return

    

def gui_main():
    """Skapar ett fönster och kör loopen tills fönstret
    stängs."""
    root = tk.Tk()
    root.title("Arga Troll")

    GuiView()

    root.mainloop()
    return


def main():
    """Startar gui:t om -g flaggan ges. Annars introduceras 
    spelet i terminalen, ett board skapas med specifik 
    storlek och diverse funktioner kallas tills boardet är
    löst. Löses antingen av en algoritm eller användare. Om 
    användaren ska lösa bedes denne om x-koordinat för troll 
    "*" på var rad och boardet skrivs ut i terminalen mellan 
    varje steg. Om ett troll inte är godkänt förloras spelet 
    och programmet avslutas. Om board_size antal godkända 
    troll har placerats körs vinst-sekvensen."""

    if len(sys.argv) > 1 and sys.argv[1] == "-g":
        return gui_main()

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

    winning_sequence(board, None, USER)


if __name__ == "__main__":
    main()