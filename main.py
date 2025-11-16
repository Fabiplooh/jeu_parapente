import time
import curses
import random 

LEFT = 0
RIGHT = 1

END = -1
MOVE = 1
REPLAY = 2

"""Parametre modifiable pour équilibrer"""
max_duration = 10
brise_force = 1

"""
idée à rajouter :
    - Ajouter degeulante 
    - Dessiner les thermiques pas d'un coup mais progressivement et équilibrer leurs durées 
    - ajouter des oiseaux qui vont aux endroits où les thermiques vont se creer 
    - Ajouter des montagnes qui augmentes la proba d'un thermique 
    - Changement de direction de la brise 
    - Ajouter un systeme de scrolls 
"""



class Player : 
    def __init__(self, line, column) :
        self.grounded = False
        self.speed_x = 2
        self.speed_y = 1
        self.pos_line = line
        self.pos_column = column
        self.cur_dir = RIGHT
        self.init_value = [line, column, self.speed_x, self.speed_y, self.cur_dir]
    
    def isGrounded(self, map):
        if self.pos_line >= map.height-1:
            self.grounded = True
    

    def move(self, new_line, new_column, map):
        if (0<=new_line<map.height):
            self.pos_line = new_line
        
        if  0<=new_column<map.widgth :
            self.pos_column = new_column
        
        self.isGrounded(map)
   
    def reset_player(self):
        self.pos_line = self.init_value[0]
        self.pos_column = self.init_value[1]
        self.speed_x = self.init_value[2]
        self.speed_y = self.init_value[3]
        self.cur_dir = self.init_value[4]
        self.grounded = False

    def check_thermique(self, map, thermiques):
        self.speed_y = 1
        for t in thermiques :
            if t.pos_column <= self.pos_column < t.pos_column + t.length :
                top_line = map.height - 1 - t.cur_length
                bot_line = map.height -1
                if top_line <= self.pos_line <= bot_line : 
                    force = t.get_force(self.pos_column)
                    self.speed_y = -force
                    return 

class Map : 
    def __init__(self, widgth, height):
        self.widgth= widgth
        self.height=height
        self.map=[[0 for _ in range (self.widgth)] for _ in range (self.height)]

    def get(self, line, column):
        if (0<=line<self.height and 0<=column<self.widgth):
            return self.map[line][column]

    def set(self, value, ligne, colonne):
        if (0<=ligne<self.height and 0<=colonne<self.widgth):
            self.map[ligne][colonne]=value
   
    def reset_map(self):
        self.map=[[0 for _ in range (self.widgth)] for _ in range (self.height)]


class Score:
    def __init__ (self):
        self.score = 0
        self.best_score = 0
        self.record_beaten = False 

    def update_score (self) : 
        self.score+= 1

    def update_high_score(self):
        if self.score > self.best_score : 
            self.best_score = self.score
            self.record_beaten = True
            return self.record_beaten
        return self.record_beaten 

    def reset_score(self):
        self.score = 0
        self.record_beaten = False
           
class Draw : 
    def __init__(self, stdscr, map, score, player, brise):
        self.stdscr = stdscr
        self.map = map
        self.score = score
        self.player = player
        self.brise = brise 

    def draw_score(self):
        self.stdscr.addstr(self.map.height, self.map.widgth, "Score : " + str(self.score.score))
        

    def draw_high_score (self):
        if self.score.update_high_score():
            if self.score.record_beaten :
                self.stdscr.addstr(self.map.height, self.map.widgth, "Score battu ! meilleur score :" + str(self.score.best_score))
                return
        self.stdscr.addstr(self.map.height, self.map.widgth, "Score actu : " + str(self.score.score) + ", meilleur score : " + str(self.score.best_score))

    def draw_map (self) :
        for line in range(self.map.height) :
            for column in range(self.map.widgth) :
                cur_case = self.map.map[line][column]
                if line == self.player.pos_line and column == self.player.pos_column : 
                    if self.player.cur_dir == RIGHT :
                        cur_case = ">"
                    else : 
                        cur_case = "<"
                elif self.map.map[line][column] == 0 : 
                    cur_case = "."
                    if self.map.height-1 == line : 
                        cur_case = "_"
                elif self.map.map[line][column] > 0 :
                    cur_case = "~"
                self.stdscr.addstr(line, column, cur_case)
        self.draw_player_parap()
        self.draw_brise()

    def draw_player_parap (self):
        """
          CHAT GPT : 
        """
        # sprite de la voile (3 lignes). espaces sont ignorés => on ne gomme pas la map
        sprite = [
            " .---.",
            "/     \\",
            "\\     /",
        ]

        base_line = self.player.pos_line
        base_col = self.player.pos_column

        # on veut que la voile soit juste au-dessus du joueur :
        # si sprite a N lignes, la première ligne doit être à base_line - N
        start_line = base_line - len(sprite)

        for i, s_line in enumerate(sprite):
            draw_line = start_line + i
            start_col = base_col - (len(s_line) // 2)

            for j, ch in enumerate(s_line):
                if ch == " ":
                    continue  # ne pas écraser le fond
                draw_col = start_col + j
                if 0 <= draw_line < self.map.height and 0 <= draw_col < self.map.widgth:
                    try:
                        # addch pour 1 caractère est plus sûr
                        self.stdscr.addch(draw_line, draw_col, ch)
                    except curses.error:
                        # ignore si hors écran
                        pass

    def draw_end(self):
        self.stdscr.clear()
        self.stdscr.addstr(self.map.height//2, self.map.widgth//2, "Fin")
        self.stdscr.addstr(self.map.height//2, self.map.widgth//2, "Appuyez sur 'ENTER' pour reset ou 'q' pour quitter")

    def draw_brise(self) :    
        symbol = "~>" if self.brise.brise_direction == RIGHT else "<~"

        #valeur a modifier pour changer le nombre de symbole de vent qui apparait
        amount = 3

        for _ in range(amount):
            line = random.randint(0, self.map.height - 1)
            col = random.randint(0, self.map.widgth - 2) #-2 car 2 caracteres à dessiner 

            if (self.map.map[line][col] == 0 and col + 1 < self.map.widgth and self.map.map[line][col + 1] == 0 ):
                self.stdscr.addstr(line, col, symbol)

class Thermique :
    def __init__(self, map):
        self.length=random.choice([1,3,5])
        self.length_thermique = random.randint(map.height//2,map.height-1)
        self.pos_column= random.randint(0,map.widgth-1)
        self.time_spawn = time.time()

        self.cur_length = 1

        self.duration = random.randint(0,max_duration)

    def place(self, map) :
        for j in range (self.length):
            if self.pos_column + j < map.widgth:
                current = map.get(map.height-1, self.pos_column+j)
                map.set(current+1, map.height -1  , self.pos_column+j)
   
    def update_thermique(self,map):
        if self.cur_length >= self.length_thermique:
            return  
        for j in range(self.length):
            col = self.pos_column + j
            if col < map.widgth:
                line = map.height - 1 - self.cur_length
                if 0 <= line < map.height:
                    current = map.get(line, col)
                    if current is not None:
                        map.set(current + 1, line, col)

        self.cur_length+= 1 


    def delete_thermique(self, map):
        for i in range(self.length_thermique):
            for j in range(self.length):
                col = self.pos_column + j
                if col < map.widgth:
                    line = map.height - 1 - i
                    if 0 <= line < map.height:
                        current = map.get(line, col)
                        if current is not None and current > 0:
                            map.set(current - 1, line, col)

        #for j in range (self.length):
            #for i in range(self.length_thermique):
                #if self.pos_column + j < map.widgth:
                    #current =map.get(map.height-1-i, self.pos_column+j)
                    #map.set(current-1, map.height - i- 1 , self.pos_column+j) 

    def get_force(self, player_column):
        center = (self.pos_column) + self.length//2
        distance = abs(player_column - center)
        max_force = 3
        cur_force = max_force - distance
        return max (0,cur_force)

class Brise : 
    def __init__(self):
        self.brise_force = brise_force
        r = random.choice([1,2])
        if (r == 1) : self.brise_direction = RIGHT 
        else : self.brise_direction = LEFT 
    
    def change_brise_direction(self):
        self.brise_direction = 1 - self.brise_direction 

class Game : 
    def __init__ (self, stdscr) :
         self.stdscr = stdscr
         self.stdscr.nodelay(True)
         
         self.map = Map(20 , 20)
         self.player = Player(0 , 5)
         self.score = Score()
         self.brise = Brise()
         
         self.draw = Draw(self.stdscr, self.map, self.score, self.player, self.brise )
         self.draw.draw_map()

         self.thermiques = []
         self.last_thermique_spawn = time.time()
         self.next_thermique_spawn = random.randint(1,10)

    def create_thermiques(self):
        now = time.time()
        if now - self.last_thermique_spawn >= self.next_thermique_spawn : 
            self.thermiques.append(Thermique(self.map))
            self.thermiques[-1].place(self.map)
            
            self.last_thermique_spawn = now
            self.next_thermique_spawn = random.randint(1,3)

    def update_thermiques(self):
        for t in self.thermiques : 
            if t.cur_length < t.length_thermique :
                t.update_thermique(self.map)

    def despawn_thermiques(self):
        for t in self.thermiques : 
            now= time.time()
            if now - t.time_spawn >= t.duration : 
                t.delete_thermique(self.map)
                self.thermiques.remove(t)

    def detect_input(self) : 
         key = -1
         while True : 
             k = self.stdscr.getch()
             if k == -1 : 
                 break
             key = k
         if key == -1 : return 

         if(key == curses.KEY_RIGHT):
             self.player.cur_dir = RIGHT
             return MOVE
         elif(key == curses.KEY_LEFT):
             self.player.cur_dir = LEFT
             return MOVE
         elif(key==113): #113 -> q
             return END
         elif(key == 10): #10 -> entrée
             return REPLAY 

    def isFinish(self):
        return self.player.grounded

    def reset(self):
        self.score.reset_score()
        self.player.reset_player()
        self.map.reset_map()
        self.thermiques = []
        self.stdscr.clear()

    def update(self):
        if (self.isFinish()):
            self.draw.draw_end()
            self.draw.draw_high_score()
        else : 
            self.draw.draw_map()
            self.score.update_score()
            self.draw.draw_score()
        self.stdscr.refresh()

    def update_pos_player(self):
        """
        A chaque seconde, le joueur va descendre ou monter (thermique) et bouger d'un coté ou de l'autre. 
        """
        if (self.player.grounded) : 
            return

        self.player.check_thermique(self.map, self.thermiques)

        if(self.player.cur_dir == LEFT) : 
            if self.player.cur_dir == self.brise.brise_direction : 
                    new_column = self.player.pos_column-self.player.speed_x - self.brise.brise_force
            else : 
                    new_column = self.player.pos_column-self.player.speed_x + self.brise.brise_force

        elif(self.player.cur_dir == RIGHT):
            if self.player.cur_dir == self.brise.brise_direction : 
                    new_column = self.player.pos_column + self.player.speed_x + self.brise.brise_force
            else : 
                    new_column = self.player.pos_column + self.player.speed_x - self.brise.brise_force

        new_line = self.player.pos_line +  self.player.speed_y
        #On applique la vitesse verticale
        self.player.move(new_line, new_column, self.map)

    def run(self):
        input = MOVE
        while input != END : 
            input = self.detect_input()
            if input == REPLAY : 
                self.reset()
            self.update_pos_player()
            self.create_thermiques()
            self.update_thermiques()
            self.despawn_thermiques()
            self.update()
            time.sleep(0.5)

def main (stdscr):
    game = Game(stdscr)
    game.run()

if __name__ == "__main__" :
    curses.wrapper(main)
