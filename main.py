import pyxel

SCENE_TITRE = 0
SCENE_JEU = 1
SCENE_GAMEOVER = 2

NOMBRE_ETOILES = 100
COULEUR_ETOILE_HAUT = 7
COULEUR_ETOILE_BAS = 7

JOUEUR_LARGEUR = 8
JOUEUR_HAUTEUR = 8
VITESSE_JOUEUR = 2

TIR_LARGEUR = 5
TIR_HAUTEUR = 8
COULEUR_TIR = 11
VITESSE_TIR = 4

ENNEMI_LARGEUR = 20
ENNEMI_HAUTEUR = 10
VITESSE_ENNEMI = 1.5

EXPLOSION_RAYON_DEBUT = 1
EXPLOSION_RAYON_FIN = 8
COULEUR_EXPLOSION_INT = 7
COULEUR_EXPLOSION_EXT = 10

liste_ennemis = []
liste_tirs = []
liste_explosions = []


def update_entites(entites):
    """Met à jour toutes les entités (tirs, ennemis, explosions)"""
    for entite in entites:
        entite.update()


def draw_entites(entites):
    """Dessine toutes les entités à l’écran"""
    for entite in entites:
        entite.draw()


def nettoyer_entites(entites):
    """Supprime les entités qui ne sont plus en vie ou disparue de jeu"""
    for i in range(len(entites) - 1, -1, -1):
        if not entites[i].en_vie:
            del entites[i]


class ArrierePlan:
    def __init__(self):
        self.etoiles = [(pyxel.rndi(0, 119),
                         pyxel.rndi(0, 159),
                         pyxel.rndf(1, 2.5))
                        for j in range(NOMBRE_ETOILES)]

    def update(self):
        # fait défiler les étoiles vers le bas
        for i, (x, y, vitesse) in enumerate(self.etoiles):
            y += vitesse
            if y >= pyxel.height:
                y -= pyxel.height
            self.etoiles[i] = (x, y, vitesse)

    def draw(self):
        # dessine les étoiles à l’écran
        for x, y, vitesse in self.etoiles:
            pyxel.pset(x, y, COULEUR_ETOILE_HAUT if vitesse > 1.8 else COULEUR_ETOILE_BAS)


class Joueur:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.en_vie = True
        self.regarde_droite = True

    def update(self):
        # déplacement du joueur
        if pyxel.btn(pyxel.KEY_LEFT):
            self.x -= VITESSE_JOUEUR
            self.regarde_droite = False
        if pyxel.btn(pyxel.KEY_RIGHT):
            self.x += VITESSE_JOUEUR
            self.regarde_droite = True
        if pyxel.btn(pyxel.KEY_UP):
            self.y -= VITESSE_JOUEUR
        if pyxel.btn(pyxel.KEY_DOWN):
            self.y += VITESSE_JOUEUR

        # empêche le joueur de sortir de l’écran
        self.x = int(max(0, min(self.x, pyxel.width - JOUEUR_LARGEUR)))
        self.y = int(max(0, min(self.y, pyxel.height - JOUEUR_HAUTEUR)))

        # tir les balles vers la droite
        if pyxel.btnp(pyxel.KEY_SPACE):
            Tir(self.x + JOUEUR_LARGEUR, self.y + JOUEUR_HAUTEUR // 2 - TIR_HAUTEUR // 2)

    def draw(self):
        # affiche le sprite du joueur
        largeur = 8 if self.regarde_droite else -8
        pyxel.blt(self.x, self.y, 0, 5, 8, largeur, 16, 5, 0, 1.2)


class Tir:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.en_vie = True
        liste_tirs.append(self)

    def update(self):
        # le tir avance vers la droite
        self.x += VITESSE_TIR
        if self.x > pyxel.width + TIR_LARGEUR:
            self.en_vie = False

    def draw(self):
        pyxel.blt(self.x, self.y, 0, 20, 60, 8, 8, 5, 0, 1.2)


class Ennemi:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.en_vie = True
        liste_ennemis.append(self)

    def update(self):
        # l’ennemi se déplace vers la gauche
        self.x -= VITESSE_ENNEMI
        self.x = int(self.x)
        self.y = int(self.y)

        # supprime l’ennemi s’il sort de l’écran
        if self.x < -ENNEMI_LARGEUR:
            self.en_vie = False

    def draw(self):
        pyxel.blt(self.x, self.y, 0, 0, 120, 16, 16, 5, 0, 1)


class Explosion:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.rayon = EXPLOSION_RAYON_DEBUT
        self.en_vie = True
        liste_explosions.append(self)

    def update(self):
        # grandi le rayon du cercle jusqu’à sa disparition
        self.rayon += 1
        if self.rayon > EXPLOSION_RAYON_FIN:
            self.en_vie = False

    def draw(self):
        pyxel.circ(self.x, self.y, self.rayon, COULEUR_EXPLOSION_INT)


class App:
    def __init__(self):
        pyxel.init(128, 128, title="Invasion Galactique")
        pyxel.load("3.pyxres")
        self.scene = SCENE_TITRE
        self.score = 0
        self.arriere_plan = ArrierePlan()
        self.joueur = Joueur(pyxel.width // 4, pyxel.height // 2)
        pyxel.run(self.update, self.draw)

    def update(self):
        # quitte le jeu avec Q
        if pyxel.btn(pyxel.KEY_Q):
            pyxel.quit()

        self.arriere_plan.update()

        if self.scene == SCENE_TITRE:
            # lance le jeu avec Entrée
            if pyxel.btnp(pyxel.KEY_RETURN):
                self.scene = SCENE_JEU

        elif self.scene == SCENE_JEU:
            # apparition d’un ennemi à droite toutes les 15 frames
            if pyxel.frame_count % 15 == 0:
                Ennemi(pyxel.width, pyxel.rndi(0, pyxel.height - ENNEMI_HAUTEUR))

            # Collision balle / ennemi
            for ennemi in liste_ennemis:
                for tir in liste_tirs:
                    if (ennemi.x < tir.x + TIR_LARGEUR and
                        ennemi.x + ENNEMI_LARGEUR > tir.x and
                        ennemi.y < tir.y + TIR_HAUTEUR and
                        ennemi.y + ENNEMI_HAUTEUR > tir.y):
                        ennemi.en_vie = False
                        tir.en_vie = False
                        self.score += 10
                        Explosion(ennemi.x + 4, ennemi.y + 4)

            # Collision joueur / ennemi
            for ennemi in liste_ennemis:
                if (self.joueur.x < ennemi.x + ENNEMI_LARGEUR and
                    self.joueur.x + JOUEUR_LARGEUR > ennemi.x and
                    self.joueur.y < ennemi.y + ENNEMI_HAUTEUR and
                    self.joueur.y + JOUEUR_HAUTEUR > ennemi.y):
                    self.scene = SCENE_GAMEOVER
                    break

            # mise à jour de tout
            self.joueur.update()
            update_entites(liste_tirs)
            update_entites(liste_ennemis)
            update_entites(liste_explosions)
            nettoyer_entites(liste_tirs)
            nettoyer_entites(liste_ennemis)
            nettoyer_entites(liste_explosions)

        elif self.scene == SCENE_GAMEOVER:
            # retour dans le jeu après un game over
            if pyxel.btnp(pyxel.KEY_RETURN):
                self.scene = SCENE_JEU
                self.score = 0
                liste_ennemis.clear()
                liste_tirs.clear()
                liste_explosions.clear()
                self.joueur.x = pyxel.width // 4
                self.joueur.y = pyxel.height // 2

    def draw(self):
        pyxel.cls(0)
        self.arriere_plan.draw()

        if self.scene == SCENE_TITRE:
            pyxel.text(30, 50, "NETTOYAGE GALACTIQUE", 7)
            pyxel.text(32, 80, "APPUYER SUR ENTREE", 12)
        elif self.scene == SCENE_JEU:
            self.joueur.draw()
            draw_entites(liste_tirs)
            draw_entites(liste_ennemis)
            draw_entites(liste_explosions)
            pyxel.text(4, 4, f"SCORE: {self.score}", 7)
        elif self.scene == SCENE_GAMEOVER:
            pyxel.text(50, 50, "GAME OVER", 8)
            pyxel.text(32, 80, "APPUYER SUR ENTREE", 7)


App()
