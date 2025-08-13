import asyncio
import getpass
import json
import os
import random
import websockets 

def heuristic(x, y):
    #função heurística de distância de Manhattan.
    h=abs(y[0] - x[0]) + abs(y[1] - x[1])
    return h
last_keys = []
close_enemies = []
inic=[0,1]

async def agent_loop(server_address="localhost:8000", agent_name="student"):
    """Example client loop."""
    async with websockets.connect(f"ws://{server_address}/player") as websocket:
        # Receive information about static game properties
        await websocket.send(json.dumps({"cmd": "join", "name": agent_name}))
        print("Connected to server!")

        while True:
            try:
                state = json.loads(await websocket.recv())  # receive game update, this must be called timely or your game will get out of sync with the server
                print (state)
                
                if 'size' in state:
                    size=state['size']
                    max_columns=size[0]
                    max_rows=size[1]

                
                coords_digdug = state.get("digdug")
                print("Digdug coords = ",coords_digdug)
               

                coords_rocks = state.get("rock",[])

                if 'rocks' in state:
                    coords_rocks.clear()
                    for rock in state["rocks"]:
                        if "pos" in rock:
                            coords_rocks.append(rock["pos"]) 
                
                
                key=''

                enemies = state.get("enemies",[])

                if enemies:
                    nearest_enemy = min(enemies, key=lambda e: heuristic(coords_digdug, e['pos']))
                    distance_to_enemy = heuristic(coords_digdug, nearest_enemy['pos'])
                    nearest_rock = min(coords_rocks, key=lambda r: heuristic(coords_digdug, r))
                    print("nearest enemy: ",nearest_enemy)

                    for e in enemies:
                        if heuristic(coords_digdug, e['pos']) <= 3:
                            close_enemies.append(e) #detetar inimigos perto do digdug

                    


                    if coords_rocks:
                        distance_to_rock = heuristic(coords_digdug, nearest_rock)
                    
                    print("Nearest enemy pos: ",nearest_enemy['pos'])                    


                    if distance_to_enemy > 3: #se estiver a mais de 3 de distancia do inimigo vai até ele 
                        if nearest_enemy['pos'][0] > coords_digdug[0]:
                            key = "d"
                        elif nearest_enemy['pos'][1] > coords_digdug[1]:
                            key = "s"
                        elif nearest_enemy['pos'][0] < coords_digdug[0]:
                            key = "a"             
                        elif nearest_enemy['pos'][1] < coords_digdug[1]:
                            key = "w"
                    
                    if distance_to_enemy == 3 or distance_to_enemy ==2: #se estiver a 3 ou 2 de distancia do inimigo vai até ele
                        key = "A"


                    if nearest_enemy['name'] == 'Fygar': #metodo para matar Fygar
                        if nearest_enemy['pos'][1] != coords_digdug[1]: #se não estiver na mesma linha do digdug
                            if nearest_enemy['pos'][1] > coords_digdug[1]: #abaixo do digdug
                                if distance_to_enemy <=3:
                                    if nearest_enemy['dir'] == 3: #esquerda
                                        if nearest_enemy['pos'][0] > coords_digdug[0]: #direita do digdug
                                            cimaFygaresquerda=[nearest_enemy['pos'][0]+3,nearest_enemy['pos'][1]] #direita do fygar
                                            if cimaFygaresquerda[1]>coords_digdug[1]: 
                                                key = "s" 
                                            if cimaFygaresquerda[0]>coords_digdug[0]:
                                                key = "d"
                                    if nearest_enemy['dir'] == 1: #direita
                                        if nearest_enemy['pos'][0] < coords_digdug[0]: #esquerda do digdug
                                            cimaFygaresquerda=[nearest_enemy['pos'][0]-3,nearest_enemy['pos'][1]] #esquerda do fygar
                                            if cimaFygaresquerda[1]>coords_digdug[1]:
                                                key = "s"
                                            if cimaFygaresquerda[0]<coords_digdug[0]:
                                                key = "a"
                                        
                                                            
                            if nearest_enemy['pos'][1] < coords_digdug[1]: #acima do digdug
                                if nearest_enemy['pos'][1] == 0: #se estiver na linha 0
                                    cimaFygardireita=[nearest_enemy['pos'][0]-4,0] #esquerda do fygar
                                    cimaFygaresquerda=[nearest_enemy['pos'][0]+4,0] #direita do fygar
                                    if nearest_enemy['dir'] == 3: #esquerda
                                        if cimaFygaresquerda[1]<coords_digdug[1]: 
                                            key = "w"
                                        if cimaFygaresquerda[0]>coords_digdug[0]:
                                            key = "d" #vai para +4 direita  
                                    if nearest_enemy['dir'] == 1: #direita
                                        if cimaFygardireita[1]<coords_digdug[1]:
                                            key = "w"
                                        if cimaFygardireita[0]<coords_digdug[0]:
                                            key = "a" #vai para -4 esquerda

                                if nearest_enemy['pos'][1] != 0: #se não estiver na linha 0
                                    if nearest_enemy['dir'] == 3: #esquerda
                                        if nearest_enemy['pos'][0] > coords_digdug[0]: #direita do digdug
                                            cimaFygardireita=[nearest_enemy['pos'][0]+4,nearest_enemy['pos'][1]-2] #direita do fygar e acima
                                            if cimaFygardireita[1]<coords_digdug[1]:
                                                key = "w"
                                            if cimaFygardireita[0]<coords_digdug[0]:
                                                key = "d" #vai para +4 direita
                                    if nearest_enemy['dir'] == 1: #direita
                                        if nearest_enemy['pos'][0] < coords_digdug[0]: #esquerda do digdug
                                            cimaFygaresquerda=[nearest_enemy['pos'][0]-4,nearest_enemy['pos'][1]-2] #esquerda do fygar e acima
                                            if cimaFygaresquerda[1]<coords_digdug[1]:
                                                key = "w"
                                            if cimaFygaresquerda[0]>coords_digdug[0]:
                                                key = "a" #vai para -4 esquerda

                        if nearest_enemy['pos'][1] == coords_digdug[1]: #mesma linha do digdug
                            if coords_digdug[1] != 0: #se não estiver na linha 0
                                if distance_to_enemy < 6: #se estiver a 5 ou menos de distancia
                                        if nearest_enemy['dir'] == 3: #esquerda
                                            if nearest_enemy['pos'][0] > coords_digdug[0]: #a apontar para o digdug
                                                key = "w"
                                        if nearest_enemy['dir'] == 1: #direita
                                            if nearest_enemy['pos'][0] < coords_digdug[0]: #a apontar para o digdug
                                                key = "w"
                                        if nearest_enemy['dir'] == 2 or nearest_enemy['dir'] == 4: #cima ou baixo
                                            topFygar=[nearest_enemy['pos'][0],nearest_enemy['pos'][1]-2] #acima do fygar
                                            if topFygar[1]>coords_digdug[1]:
                                                key = "s"
                                            if topFygar[0]<coords_digdug[0]:
                                                key = "a"
                                            if topFygar[0]>coords_digdug[0]:
                                                key = "d"
                                            if topFygar[1]<coords_digdug[1]:
                                                key = "w"

                                            
                            if coords_digdug[1] == 0: #se estiver na linha 0
                                if distance_to_enemy < 6:
                                    if nearest_enemy['dir'] == 3: #esquerda
                                        if nearest_enemy['pos'][0] > coords_digdug[0]: # a direita do digdug
                                            key = "s"
                                    if nearest_enemy['dir'] == 1: #direita
                                        if nearest_enemy['pos'][0] < coords_digdug[0]: # a esquerda do digdug
                                            key = "s"

                        
                    if len(close_enemies)>1: #se tiver mais que 1 inimigo perto do digdug tenta atrair os inimigos para o inicio, para os tirar do jogo
                        if inic[0] < coords_digdug[0]:
                            key = "a"
                        if inic[1] < coords_digdug[1]:
                            key = "w"
                                
                    
                        
                    if distance_to_enemy == 1:
                        # metodo default para fugir dos inimigos
                        if nearest_enemy['pos'][0]<coords_digdug[0]:
                            key = "d"
                        if nearest_enemy['pos'][0]>coords_digdug[0]:
                            key = "a"
                        if nearest_enemy['pos'][1]<coords_digdug[1]:
                            if coords_digdug[1] == max_rows-1:
                                key="a"
                            if coords_digdug[1] != max_rows-1:
                                key = "s"
                        if nearest_enemy['pos'][1]>coords_digdug[1]:
                            if coords_digdug[1] == 0:
                                key="a"
                            if coords_digdug[1] != 0:
                                key = "w"   
                            

                        if coords_digdug[0] == 0: #cantos
                            if last_keys[-1] == 'a':                               
                                key="w"
                            if coords_digdug[1] == 0:
                                if last_keys[-1] == "a":
                                    key="s"
                                if last_keys[-1] == "w":
                                    key="d"
                            if coords_digdug[1] == max_rows-1:
                                if last_keys[-1] == "a":
                                    key="w"
                                if last_keys[-1] == "s":
                                    key="d" 

                        if coords_digdug[1] == 0: #cantos
                            if last_keys[-1] == 'w':
                                key="a"
                            if coords_digdug[0] == 0:
                                if last_keys[-1] == "a":
                                    key="s"
                                if last_keys[-1] == "w":
                                    key="d"
                            if coords_digdug[0] == max_columns-1: 
                                if last_keys[-1] == "d":
                                    key="s"
                                if last_keys[-1] == "w":
                                    key="a"
                                   
                        if coords_digdug[0] == max_columns-1: #cantos
                            if last_keys[-1] == 'd':    
                                key="w"
                            if coords_digdug[1] == 0:
                                if last_keys[-1] == "w":
                                    key="a"
                                if last_keys[-1] == "d":
                                    key="s"
                            if coords_digdug[1] == max_rows-1:
                                if last_keys[-1] == "s":
                                    key="a"
                                if last_keys[-1] == "d":
                                    key="w"                             
                        
                        if coords_digdug[1] == max_rows-1: #cantos
                            if last_keys[-1] == 's':
                                key="a"
                            if coords_digdug[0] == 0:
                                if last_keys[-1] == "a":
                                    key="w"
                                if last_keys[-1] == "s":
                                    key="d"
                            if coords_digdug[0] == max_columns-1:
                                if last_keys[-1] == "s":
                                    key = "a"
                                if last_keys[-1] == "d":
                                    key = "w" 
                        
                        
                    

                    
                    
                    #NAO BATER EM ROCHAS
                    if distance_to_rock <= 1:
                        #0 x 0
                        #0 1 0
                        #0 0 0

                        if coords_digdug[0] == nearest_rock[0] and coords_digdug[1] < nearest_rock[1]:
                            if distance_to_enemy != 1:  # vai até ao inimigo
                                if nearest_enemy['pos'][1] > coords_digdug[1]: #inimigo abaixo
                                    if nearest_enemy['pos'][0] < coords_digdug[0]:
                                        key = "a"                                
                                    if nearest_enemy['pos'][0] > coords_digdug[0]:
                                        key = "d"
                                    if nearest_enemy['pos'][0] == coords_digdug[0]:
                                        key = "a"
                            if distance_to_enemy == 1: # foge do inimigo
                                if nearest_enemy['pos'][0] == coords_digdug[0]: 
                                    if last_keys[-1] == "s":
                                        key = "a"
                                if nearest_rock[0] == 0:
                                    if last_keys[-1] == "s":
                                        key = "d"
                                if nearest_rock[0] == max_columns-1:
                                    if last_keys[-1] == "s":
                                        key = "a"
                                    
                                    
                        #0 0 x
                        #0 1 0
                        #0 0 0   
                        if coords_digdug[0] > nearest_rock[0] and coords_digdug[1] < nearest_rock[1]:  
                            if distance_to_enemy == 1:
                                if last_keys[-1] == "s":
                                    key="s" 
                            

                        #0 0 0
                        #0 1 x
                        #0 0 0
                        if coords_digdug[0] > nearest_rock[0] and coords_digdug[1] == nearest_rock[1]:                            
                            if distance_to_enemy != 1:  # vai até ao inimigo
                                if nearest_enemy['pos'][1] > coords_digdug[1]: #inimigo abaixo
                                    if nearest_enemy['pos'][0] < coords_digdug[0]:
                                        key = "s"
                                if nearest_enemy['pos'][1] < coords_digdug[1]:
                                    if nearest_enemy['pos'][0] < coords_digdug[0]:
                                        key = "w"           
                                if nearest_enemy['pos'][1] == coords_digdug[1]:
                                    if nearest_enemy['pos'][0] < coords_digdug[0]:
                                        key = "s"                 
                            if distance_to_enemy == 1:  # foge do inimigo
                                if nearest_enemy['pos'][1] == coords_digdug[1]: #inimigo acima
                                     key = "s"
                                if nearest_rock[1] == 0:
                                    if last_keys[-1] == "a":
                                        key = "s"
                                if nearest_rock[1] == max_rows-1:
                                    if last_keys[-1] == "a":
                                        key = "s"
                                    
                            
                               
                            
                        #0 0 0
                        #0 1 0
                        #0 0 x
                        if coords_digdug[0] > nearest_rock[0] and coords_digdug[1] > nearest_rock[1]:
                            if distance_to_enemy == 1:
                                if last_keys[-1] == "a":
                                    key="a"
                                if last_keys[-1] == "d":
                                    key="d"
                                if last_keys[-1] == "w":
                                    key="a"
                                if last_keys[-1] == "s":
                                    key="a"
                            
                        #0 0 0
                        #0 1 0
                        #0 x 0
                        if coords_digdug[0] == nearest_rock[0] and coords_digdug[1] > nearest_rock[1]:
                            if last_keys[-1] == "a":
                                key="a" 
                            if last_keys[-1] == "d":
                                key="d"
                            if last_keys[-1] == "w":
                                key="a"
                            if nearest_rock[0] == 0:
                                if last_keys[-1] == "w":
                                    key="d"
                            if nearest_rock[0] == max_columns-1:
                                if last_keys[-1] == "w":
                                    key="a"
                            
                            
                            
                        #0 0 0
                        #0 1 0
                        #x 0 0
                        if coords_digdug[0] < nearest_rock[0] and coords_digdug[1] > nearest_rock[1]:
                            if distance_to_enemy == 1:
                                if last_keys[-1] == "a":
                                    key="a"
                                if last_keys[-1] == "d":
                                    key="d"
                                if last_keys[-1] == "w":
                                    key="d"
                                if last_keys[-1] == "s":
                                    key="d"
                            
                                


                        #0 0 0
                        #x 1 0
                        #0 0 0
                        if coords_digdug[0] < nearest_rock[0] and coords_digdug[1] == nearest_rock[1]:
                            if distance_to_enemy != 1:  # vai até ao inimigo
                                if nearest_enemy['pos'][1] > coords_digdug[1]: #inimigo abaixo
                                    if nearest_enemy['pos'][0] > coords_digdug[0]:
                                        key = "s"     
                                if nearest_enemy['pos'][1] < coords_digdug[1]: #inimigo acima
                                    if nearest_enemy['pos'][0] > coords_digdug[0]:
                                        key = "w"                   
                                if nearest_enemy['pos'][1] == coords_digdug[1]:
                                    if nearest_enemy['pos'][0] > coords_digdug[0]:
                                        key = "s"          
                            if distance_to_enemy == 1:
                                if nearest_enemy['pos'][1] == coords_digdug[1]:
                                    key = "s"
                                if nearest_rock[1] == 0:
                                    if last_keys[-1] == "d":
                                        key = "s"
                                if nearest_rock[1] == max_rows-1:
                                    if last_keys[-1] == "d":
                                        key = "w"

                            
                        #x 0 0
                        #0 1 0
                        #0 0 0
                        if coords_digdug[0] < nearest_rock[0] and coords_digdug[1] < nearest_rock[1]:
                            if distance_to_enemy == 1:
                                if last_keys[-1] == "s":
                                    key="s"
                
                close_enemies.clear() #reset da lista de inimigos perto do digdug
                print ("Key = ",key)
                last_keys.append(key) # guardar keys anteriores
                if len(last_keys) > 150:
                    last_keys.pop(0) #apagar a key mais antiga depois de 150 gravadas
                print ("Last keys = ",last_keys)
                await websocket.send(
                    json.dumps({"cmd": "key", "key": key})
                )  # send key command to server - you must implement this send in the AI agent
                    
            except websockets.exceptions.ConnectionClosedOK:
                print("Server has cleanly disconnected us")
                return

        

# DO NOT CHANGE THE LINES BELLOW
# You can change the default values using the command line, example:
# $ NAME='arrumador' python3 client.py
loop = asyncio.get_event_loop()
SERVER = os.environ.get("SERVER", "localhost")
PORT = os.environ.get("PORT", "8000")
NAME = os.environ.get("NAME", getpass.getuser())
loop.run_until_complete(agent_loop(f"{SERVER}:{PORT}", NAME))