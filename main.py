import cv2
import mediapipe as mp
import numpy as np
import random

import pygame
pygame.mixer.init()

catch_sound = pygame.mixer.Sound("catch.mp3")
bomb_sound = pygame.mixer.Sound("bomb.mp3")

mp_hands = mp.solutions.hands
hands = mp_hands.Hands()
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

strawberry = cv2.imread("Strawberryy.png", cv2.IMREAD_UNCHANGED)
strawberry = cv2.resize(strawberry, (50, 50))

bomb = cv2.imread("bomb.png", cv2.IMREAD_UNCHANGED)
bomb = cv2.resize(bomb, (50, 50))

carrot = cv2.imread("carrot.png", cv2.IMREAD_UNCHANGED)
carrot = cv2.resize(carrot, (50, 50))

blueberry = cv2.imread("blueberry.png", cv2.IMREAD_UNCHANGED)
blueberry = cv2.resize(blueberry, (50, 50))

bunny = cv2.imread("tl.png", cv2.IMREAD_UNCHANGED)
bunny = cv2.resize(bunny, (50, 50))

print(strawberry.shape)

if not cap.isOpened():
    print("Camera NU se deschide")
    exit()

WIDTH, HEIGHT = 640, 480

def overlay_image(bg, img, x, y):
    h, w = img.shape[:2]

    for i in range(h):
        for j in range(w):
            pi = y + i
            pj = x + j
            if pi < 0 or pj < 0 or pi >= HEIGHT or pj >= WIDTH:
                continue  # sare peste pixelii în afara ecranului
            if img.shape[2] == 4:
                if img[i, j][3] != 0:
                    bg[pi, pj] = img[i, j][:3]
            else:
                bg[pi, pj] = img[i, j]

def get_random_object():
    r = random.random()

    if r < 0.4:
        return {"type": "nice", "img": carrot}
    elif r < 0.7:
        return {"type": "good", "img": strawberry}
    elif r < 0.9:
        return {"type": "bonus", "img": blueberry}
    else:
        return {"type": "bad", "img": bomb}
    
def reset_game():
    global objects, score, lives

    objects = []
    for _ in range(3):
        obj_type = get_random_object()
        objects.append({
            "x": random.randint(50, 600),
            "y": random.randint(-200, 0),
            "speed": random.uniform(3, 6),
            "type": obj_type["type"],
            "img": obj_type["img"]
        })

    score = 0
    lives = 3

objects = []
for _ in range(3):
    obj_type = get_random_object()
    objects.append({
        "x": random.randint(50, 600),
        "y": random.randint(-200, 0),
        "speed": random.uniform(3, 6),
        "type": obj_type["type"],
        "img": obj_type["img"]
    })

game_started = False
game_over = False
score = 0
x, y = 0, 0
lives = 3

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)

    #game_frame = np.full((HEIGHT, WIDTH, 3), (18, 18, 18), dtype='uint8')
    game_frame = np.zeros((HEIGHT, WIDTH, 3), dtype='uint8')

    for i in range(HEIGHT):
        shade = int(18 + (i / HEIGHT) * 20)
        game_frame[i, :] = (shade, shade, shade)

    if game_over:
        over_frame = np.zeros((HEIGHT, WIDTH, 3), dtype='uint8')

        cv2.putText(over_frame, "GAME OVER", (180, 180),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 4)

        cv2.putText(over_frame, f"Score: {score}", (220, 260),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

        cv2.putText(over_frame, "Press R to restart", (160, 330),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200, 200, 200), 2)

        cv2.imshow("Game + Camera", over_frame)

        key = cv2.waitKey(1)

        if key == ord('r'):
            reset_game()
            game_over = False
            game_started = True  # te intoarce la start screen

        elif key == 27:
            break

        continue

    if not game_started:
        start_frame = np.zeros((HEIGHT, WIDTH, 3), dtype='uint8')

        cv2.putText(start_frame, "CATCH THE FRUITS", (120, 180),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)

        cv2.putText(start_frame, "Press SPACE to start", (140, 260),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200, 200, 200), 2)

        cv2.imshow("Game + Camera", start_frame)

        key = cv2.waitKey(1)

        if key == 32:  # SPACE
            game_started = True

        elif key == 27:  # ESC
            break

        continue

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = hands.process(rgb)

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)

            h, w, _ = frame.shape

            x = int(handLms.landmark[8].x * w)
            y = int(handLms.landmark[8].y * h)

            cv2.circle(frame, (x, y), 10, (0, 255, 0), -1)
            #cv2.circle(game_frame, (x, y), 10, (0, 255, 0), -1)
            
    overlay_image(game_frame, bunny, int(x), int(y))
    
    for obj in objects:
        dynamic_speed = min(obj["speed"] + score * 0.1, 15)
        obj["y"] += dynamic_speed

        if abs(x - obj["x"]) < 30 and abs(y - obj["y"]) < 30:

            if obj["type"] == "bad":
                bomb_sound.play()
            else:
                catch_sound.play()

            if obj["type"] == "nice":
                score += 1

            elif obj["type"] == "good":
                score += 2

            elif obj["type"] == "bonus":
                score += 3

            elif obj["type"] == "bad":
                lives -= 1

            # reset obiect
            new_obj = get_random_object()
            obj["type"] = new_obj["type"]
            obj["img"] = new_obj["img"]
            obj["y"] = random.randint(-150, -100)
            obj["x"] = random.randint(50, 600)

            continue

        if obj["y"] > HEIGHT:
            lose_life = obj["type"] != "bad"  # verifici tipul vechi, inainte de reset
            
            new_obj = get_random_object()
            obj["type"] = new_obj["type"]
            obj["img"] = new_obj["img"]
            obj["y"] = random.randint(-150, -100)
            obj["x"] = random.randint(50, 600)
            
            if lose_life:
                lives -= 1
            continue

        if obj["y"] >= 0:  # deseneaza doar cand e vizibil
            overlay_image(game_frame, obj["img"], int(obj["x"]), int(obj["y"]))

    cv2.putText(frame, f"Score: {score}", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    cv2.putText(frame, f"Lives: {lives}", (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

    color = (255, 255, 255)

    if score > 21:
        color = (0, 255, 0)
    if score > 48:
        color = (0, 200, 255)

    cv2.putText(game_frame, f"Score: {score}", (10, 40),
            cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

    #cv2.imshow("Hand Tracking", frame)
    combined = cv2.hconcat([frame, game_frame])
    cv2.imshow("Game + Camera", combined)

    if lives == 0:
        game_over = True

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()