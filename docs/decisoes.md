# Decisões do Samuel
- Câmera: por trás do carro (az 0), podendo girar 360°.
- Carro: Honda hatch laranja widebody. Roda oficial: bronze 7 raios. Emblema da grade: SB1. Faixa lateral amarela quadriculada com HONDA: mantida.
- Autorizou corrigir incoerências entre ângulos e criar os ângulos que faltarem.

# Pendências
- Frames intermediários (a cada 22,5°) para o giro ficar fluido: precisam ser gerados na mesma ferramenta de arte; ver docs/pedidos-intermediarios.md quando existir.
- Pista, personagem e cenário: aguardando referências.

## Fisica do carro (2026-11-05)
- Rodas recortadas da arte oficial (traseira, traseira 3/4 direita e esquerda) por `ferramentas/arte2d/separar_rodas.py`: corpo com buraco + "poco" escuro + pneu/roda de cada roda + disco da roda desentortado (gira em tempo real). Pecas em alta resolucao em `arte/carro-honda-laranja/rig-hires/`, na escala do jogo em `demos/corrida-shibuya/img/rig/`.
- Fisica (secao FISICA DO CARRO no index.html, sem depender de canvas, portavel para Godot/Unity): modelo de 3 graus de liberdade (altura, arfagem, rolagem), mola+amortecedor por roda, transferencia de carga (freada/aceleracao/curva), meio-fio, calcada, lombadas, giro da roda = v/raio (com borrao em alta), respingos de agua nas rodas de tras.
- Velocidade maxima 180 km/h = corte de giro (7.700 rpm): limitador + pipocos aleatorios.

## Drift e efeito de giro (2026-11-05)
- Derrapagem: segurar a direcao por ~0,8 s acima de ~50% da velocidade faz o carro escorregar (slip); mostra a vista LATERAL (arte oficial 90/270 com rodas recortadas), fumaca nas rodas de tras, perde velocidade e desliza de lado. Soltar ou contra-esterçar recupera.
- Vista de tras: a banda de rodagem do pneu "rola" para baixo seguindo o giro (borrao em alta velocidade).
- Camera de primeira pessoa: aguardando a foto do interior enviada pelo Samuel.

## Luzes, escapamento e mais fisica (2026-11-05)
- Botao/tecla de drift (freio de mao, Espaco) alem da regra automatica (mantida).
- Faróis iluminando a pista, lanternas e luz de freio, setas (automaticas ao esterçar + pisca-alerta), rastro de luz vermelho das lanternas, brilho aditivo.
- Escapamento: fumaca, labareda nos pipocos, carro treme com o motor ligado.
- Fisica: inercia lateral (peso), aerodinamica abaixa o carro com a velocidade, torque do motor rola a carroceria, mais afundar na freada.

## Cockpit (primeira pessoa)
- Camadas derivadas da foto interior_01.jpg (original intacto) por `ferramentas/arte2d/preparar_cockpit.py`: fundo com buracos (para-brisa, janelas, retrovisores), volante sem mãos, luvas e antebraços separados.
- Para-brisa funcional: pista ao vivo pelo vidro, gotas de chuva, limpador (botão FAN / tecla Q), desembaçador, névoa interna.
- Volante com giro total de 190° (±95°), mola/amortecedor, contra-esterço no drift, treme em buracos. Direção mais lenta na cabine.
- Balanço da cabine (curva, aceleração, buracos); antebraços esticam até as luvas; mão direita solta o volante no freio de mão.
- Painel: ponteiro de velocidade (mostrador só vai até 140) e de rotação (x100), setas verdes, luz vermelha do freio de mão, rádio FM (sem áudio até ele enviar músicas), HEAT/FAN/HEAT = desembaçar/limpador/farol.
- Nitro: botão ou tecla N/Shift; tanque gasta e recarrega; passa de 180 km/h só enquanto ativo.
- Retrovisores: reflexo espelhado da cena (não é a visão real de trás).

## Ajustes pós-cockpit (06/11)
- Volante/braços não tremem mais parado (integração estável + tremor só em movimento).
- Câmbio: automático ou manual (botões Marcha −/+ ou teclas Z/E); em manual cada marcha tem seu limite de velocidade, aceleração própria e freio-motor; mão direita vai ao câmbio.
- Anti-lag (liga/desliga): ao soltar o acelerador em rotação alta, a rotação cai devagar com pipocos e labareda; também nas trocas.
- Câmera de fora mais perto: carro 1,5x maior.
- Linhas de velocidade em ambas as câmeras, crescem com a velocidade.

## Controles em ícones e efeito de velocidade (06/11)
- Layout sem rolagem (cabe na tela em pé e deitado), botões só com ícones, polegares embaixo (esquerda: virar e marcha; direita: freio, acelerar, freio de mão, nitro); ícones pequenos no topo (câmera 1ª pessoa, faróis, pisca, limpador, desembaçar, câmbio M, anti-lag, filtro, chuva, som).
- Alavanca de câmbio desenhada no cockpit (padrão em H, mostra a marcha); a mão direita vai até ela.
- Acima de 100 km/h: tremor de câmera, zoom (FOV), embaçado radial nas bordas e linhas de velocidade. Protótipo do CapCut dele fica para depois.

## Câmbio: alavanca grande e mão fluida (06/11)
- Alavanca maior, com boot, haste e bola com o número da marcha; move no padrão em H.
- Mão direita: sai do volante em arco, vai até a alavanca, segura enquanto troca, volta ao volante; antebraço estica junto.
- Aro do volante sob as luvas reconstruído copiando o próprio aro (sem borrão) para a mão poder sair.
- Grade do câmbio em H: 1ª/3ª/5ª puxam a alavanca para frente (cima na tela), 2ª/4ª para trás (baixo); troca de coluna passa pelo ponto morto (centro). A mão acompanha a bola. A luva existente já é um punho fechado (dedos curvados), reaproveitada para segurar a alavanca.
- Câmbio manual: a troca só entra quando a mão chega na alavanca (cockpit) ou ~0,2 s depois (câmera de fora); embreagem pisada (sem tração) enquanto a mão vai; pedidos seguidos são enfileirados.
- Próximo: mapa aberto (mundo aberto) que ele vai enviar; formatos a combinar (ver conversa).

## Mundo aberto — mapa Chicago (Driver 2) (06/11)
- Demo nova: `demos/mundo-aberto` (a do Shibuya continua intacta). Mesmo jogo, mesmas câmeras (atrás e cockpit), mesmo carro 2D e filtro pixel-art; só a pista mudou para o mapa 3D.
- Conversão: `ferramentas/mapa/converter_mapa.py` (OBJ 108 MB → 120 blocos, atlas 2048, grade de colisão). Mapa só para protótipo interno; crédito: pancakesbassoondonut (CC BY).
- Renderização em WebGL puro (`world3d.js`, sem bibliotecas), blocos carregados por proximidade, neblina/noite/farol no shader.
- Física no mapa: rumo + posição, colisão por altura do chão (prédio/vazio = parede), escorregar em parede, batida.
- Futuro: trocar texturas dos prédios por fotos de Tóquio (mesmas áreas de UV do atlas).

## Mundo aberto — ajustes (06/11/2026)
- Carro em escala do mapa no mundo aberto (CARW=.62; o 1.5x continua só na pista Shibuya).
- Colisão em 4 camadas de altura (rampas, pontes, escadas): o carro sobe/desce pela camada mais alta que alcança (degrau 0,14); cai com gravidade; câmera acompanha a inclinação.
- Mapa inteiro fica na memória (nada descarrega); carrega do mais perto pro mais longe, com barra de progresso; draw distance 6,5 -> 12 unidades (~144 m) com corte por bloco. Posições em uint16 + uniforms (menos memória).
- Buracos: telhados gerados em todos os prédios (altura da parede mais próxima) + chão escuro sob o mapa todo. Atlas ganhou um slot de cor para isso.

## Mundo aberto — física, hitbox, volante e trânsito (07/11/2026)
- Física: pneu com limite de aderência (subesterço, derrapagem, freio de mão solta a traseira), giro com inércia, ré segurando o freio parado, batida com hitbox (contorno de 16 pontos) e deslize em paredes; chão suave sem "voar" (cai só em degrau grande).
- Chão: alturas interpoladas por triângulo (camadas separadas por 0,03); obstáculos em grade de 0,1 un (postes, caixas, grades); sinais pendurados não bloqueiam. Faces de rua invertidas e frestas pequenas viram chão.
- Botão de volante na tela: arrasta e gira ±95° (190° no total), volta ao centro sozinho; alterna com as setas pelo ícone do volante.
- Trânsito (trafego.js): ruas extraídas do mapa (ferramentas/mapa/extrair_vias.py -> mapa/vias.json); carros 3D simples seguem a mão direita, limite por tipo de via (rua estreita 30, rua 40, avenida 55, via rápida 80 km/h), distância do carro da frente (IDM), semáforos com ciclo de 36 s nos cruzamentos (luz vermelha/amarela/verde desenhada), curvas mais lentas. Colisão com o jogador.
- Pendências conhecidas: faixas ficam no centro do corredor do chão (nem sempre = linha amarela do mapa); jogador não é multado por furar sinal; luz global/dia-noite e luz nos prédios ficam para depois.

## 07/11/2026 (tarde) — escala do mundo, volante de 1,5 volta, trânsito refeito
- Escala: 1 unidade do mapa = 24 m (antes 12). Carro 4,3 m = 0,18 un. Prédios agora ficam bem maiores que o carro (andares ≈ metade da altura do carro antes; agora proporcional). Câmeras, hitbox, passo de degrau, faróis e plano próximo da câmera reescalados.
- Colisão mais fina: grade de altura com célula 0,1 (2,4 m) e obstáculos com célula 0,04 (~1 m), guardados em 1 bit por célula (obs.wav = 1,5 MB).
- Volante: ±270° (1,5 volta), tanto no botão de volante da tela quanto no volante do cockpit.
- Trânsito: faixas validadas contra paredes/obstáculos/degraus (faixa que não passa no teste é descartada ou aproximada do centro), conexões em curva dentro dos cruzamentos (sem esquerda cruzando fluxo contrário), sem retorno em beco, carros param no fim de rua sem saída, cruzamentos vizinhos compartilham o ciclo do semáforo (verde 11 s / amarelo 3 s / 4 s tudo vermelho), semáforo na calçada (~4,3 m), carros do tamanho real.
- Teste automático (Playwright, sem renderizar): 3 min de trânsito simulado + 100 percursos do jogador pelas faixas. Resultado final: ~1 em 100 percursos com toque; carros dentro de parede ~1,7% das amostras (encostão de quina), sobreposição entre carros ~0,04%.
- Ferramentas: extrair_vias.py agora endireita ruas (corda ≤ 0,12) e usa parâmetros em células na nova escala.

## 08/11/2026 — iluminação, colisão com rebote, máscara de estrada, trânsito (v6)
- Colisão: batida agora rebate (BOUNCE .6) e o carro volta pra trás em vez de agarrar; degrau de subida .035 (rampas mais suaves); máscara de estrada (mapa/road.wav, gerada por ferramentas/mapa/mascara_estrada.py) impede entrar onde não há rua.
- Camadas de altura (3) mantidas como chão do carro; queda em rampa não foi reproduzida em teste, só mitigada.
- Luzes do carro: painel (I), teto (O), faróis/lanternas (T), todas liga/desliga por botão e tecla.
- Dia/noite: sol em arco leste→meio→oeste, lua à noite, céu/neblina por hora, janelas acesas à noite, sombras por heightfield (mapa/top.wav, ferramentas/mapa/heightfield_sombra.py; aproximadas, respeitam área iluminada/sombra).
- Qualidade adaptativa: desliga sombras / encurta distância / reduz carros se o FPS cair.
- Trânsito: postes só na calçada, carros menores, cedência preditiva, rede de segurança (despawn de carro preso/sobreposto).
- Limites conhecidos: ~15–25% dos carros encostam em quina; sobreposição residual no cruzamento complexo (x −79..−66, z 93..106); chuva ainda ligada por padrão ao meio-dia; tiles.json precisa regenerar TOP após rodar o conversor.

## 08/11/2026 (noite) — v7: liberdade do jogador, muretas, buracos, a pé, minimapa
- Jogador livre: removida a máscara de estrada da colisão do carro (só vale para o trânsito). Paredes agora = prédio/objeto real ou borda de viaduto (queda > ~2 m, `h < gy-.09`).
- Muretas: ferramentas/mapa/preencher_buracos.py acha bordas de pistas elevadas (>= 5 células seguidas) e gera tiles estáticos f_*.wav (concreto, 1,2 m de altura). Rodar DEPOIS do conversor/máscara/heightfield.
- Buracos: o mesmo script preenche chão vazio de baixo (rio, terrenos, faixa de ~100 m em volta do mapa) com grama no atlas (slot 63) e marca o grid como dirigível (.003).
- Dia/noite automático: 24 h em ~16 min reais; relógio no HUD.
- Trânsito: nasce proporcional ao comprimento das faixas (espalha), no máximo 2 carros por ~60 m; cada carro tem destino à frente e escolhe a conexão que o aproxima (menos giro no quarteirão).
- A pé (tecla F / botão de pessoa): desce do carro parado (< 12 km/h), anda (seta/botão; N corre), volta ao carro perto dele. Boneco de blocos provisório; carro fica estacionado e o trânsito o enxerga.
- Minimapa (tecla M / botão de pino): gira com o carro, ruas/grama/prédios, carros do trânsito em vermelho, carro estacionado em laranja; botão alterna 3 zoom e desliga.
- Pendências: sprites dos NPCs (dele), túneis, postos, mapa mais longo (a combinar), prédios onde falta (a combinar).

## Rodada de qualidade (09/11) - texturas
- Causa dos "buracos/vazios": (1) 79 faces de chao usavam paginas de textura 128/158 que nao existem no zip do mapa (ficavam cinza); (2) ~48 mil vertices de chao usavam o texel azul-acinzentado criado para telhados (retangulos cinza em pracas).
- Correcao: ferramentas/mapa/corrigir_texturas.py (rodar depois de preencher_buracos.py) remapeia essas faces para concreto/grama ja existentes no atlas. Nenhuma imagem original foi alterada.
- Pendente desta rodada: carro em alta resolucao (rig-hires), zoom mais proximo, cores mais vivas/brilho, trecho de expansao do mapa, prompts de sprites.
- Carro HD (09/11): camada nitida (#c2, 3x) por cima do canvas pixelado, montada com as camadas rig-hires dele (gerar_rig_hd.py: vidros semitransparentes por mascara de cor, tinta mais viva, brilho de verniz). Roda girando, suspensao e luzes de freio/seta/farol mantidas. Originais intactos. Reflexo e sombra continuam no rig pequeno.
- Camera mais perto (fov .88 -> .78, carro com o mesmo tamanho de tela). Pos-processamento mais vivo: 16 niveis, saturacao 1.32, contraste 1.1.
- Rodovia nova (09/11): ferramentas/mapa/rodovia.py (rodar por ultimo no pipeline) acrescenta 120 unidades (~2,9 km) ao fim do mapa: pista dupla com canteiro e guard-rails, 2 curvas, tunel (z+66..88), posto de gasolina (lado direito, z+45..62), postes, 260 arvores, placas, barreira no fim. Estende grid (dividido em grid.wav + grid2.wav por limite de 15 MB), obs, road, top; novos tiles r_*.wav; novos nos/arestas em vias.json (transito sobe a rodovia).
- Camera ainda mais perto (fov .68, distancia .22).
- UI (10/11): botao do olho (canto inferior direito) oculta/mostra os icones (lembra a escolha); toque no minimapa o aumenta (toque de novo fecha; botao do mapa troca o zoom).
- Luz dos postes do mapa a noite (mapa/postes.json, gerado por ferramentas/mapa/achar_postes2.py: postes detectados pela geometria perto das ruas; limitacao: alguns postes curvos nao foram reconhecidos) e focos dos semaforos com brilho colorido; semaforo "snapa" no poste do mapa quando existe um perto, senao usa poste proprio.
- Rodada 10/11 (2): minimapa ampliado pode ser arrastado (dedo/mouse, roda faz zoom) com botao de seguir o carro e marcador da rodovia nova; detector de postes melhorado (3654 postes); rodovia agora com 150 unidades (~3,6 km): colinas suaves (ladeiras), viaduto com rampas, tabuleiro na camada 1 e via transversal por baixo, pilares fora das faixas (testado: carro sobe, atravessa e desce). Limitacao: viaduto e colinas com formas simples.
- Rodada 11/11: turbina 55 mm (enche de ~2200 a ~5000 rpm, ate ~1,0 bar, +45% de aceleracao, alivio ao tirar o pe) com manometro BOOST no painel e leitura no HUD; volante do cockpit arrastavel na camera interna; volante de tela voltou a funcionar na horizontal (controles estavam sem clique); entrada da rodovia (via de acesso asfaltada de ~215 m + portico verde + arvores removidas do caminho); obstaculos do chao nao valem mais quando o carro esta em cima de viaduto (paredes invisiveis).
- Nitro (referencia anime enviada por ele em video/imagem): anel de chamas girando nas bordas, linhas de velocidade brancas, aberracao cromatica + zoom blur no cenario, vinheta quente e jatos de fogo (laranja, amarelo, ponta roxa) com fumaca no escape do carro.
- Multitoque (acelerar + virar ao mesmo tempo): cada botao segue o proprio dedo (captura de ponteiro), toque na tela tambem por dedo, bloqueio de zoom por pinca/menu de segurar/rolagem (que cancelavam os toques) e setas/teclas passam a vencer um volante de tela preso.
- Alivio da turbina (blow-off): som enviado por ele (myinstants, cortado em 2,4 s com fade) em audio/f_blow.wav; toca uma vez ao soltar o acelerador depois de ter pressao (volume proporcional a pressao).
- Assobio da turbina (audio dele): isolado so o assobio crescente (mascara espectral no tom e harmonicos), glissando aplainado em 3,6 kHz e emendado em loop (audio/f_apito.wav). No jogo, tom (0,6x a 1,48x, curva medida no assobio dele: 2,2 -> 5,3 kHz) e volume acompanham a pressao da turbina; alivio (f_blow) intacto.

## Backfire sincronizado com as trocas (dez/2026)
- Audio do usuario (freesound backfire) cortado em 4 estouros (`audio/f_bf0..3.wav`); `bfBurst(rpm)`: baixa 1-2, media 2-3, alta 3-4 (as vezes 5), espacamento e tom variados.
- Disparo na REDUCAO de marcha (auto e manual) e ao tirar o pe em giro alto (so com anti-lag ligado).
- Troca para cima com turbina cheia: `turboRelief()` toca o alivio dele (f_blow, intacto) + 2 flutters curtos; pressao cai junto com a troca (alvo 0 durante `shiftT`) e enche de novo depois.

## Torque da turbina 55 mm + backfire em evidencia (dez/2026)
- `torqueK()`: curva do motor aspirado (fraco abaixo de ~3000 rpm) x turbina (ate +135% com pressao cheia) x "chute" (`TB.kick`) quando a pressao entra (~0,38 bar) + afundada do corpo. 0-100 km/h: 7,7 s -> 5,7 s; 0-140: 12,7 -> 9,4 s. Velocidade maxima sobe com a pressao (+14%).
- Backfire: volume ~2x via compressor proprio (`bfBus`), rajadas maiores (baixa 2-3, media 3-4, alta 4-6).
- Corte de giro (`limiterPops`): a partir de ~6700 rpm com acelerador, rajadas irregulares de 1-5 estouros com pausas variaveis, mais intensas no corte (so com anti-lag ligado).
- Bug antigo corrigido: o gatilho de "tirou o pe" nunca disparava em fps alto (exigia a queda do acelerador em um unico quadro); agora usa trava (`liftArm`).

## Torque bruto, eco e camera (dez/2026)
- Fisica: `TQSQ` empurra a arfagem do carro enquanto a turbina empurra (frente sobe/traseira afunda); chute de +22 quando a pressao entra; mergulho de -12 na troca para cima. Camera interna e externa inclinam com a arfagem; painel desce no squat; carro externo sobe/desce 3,2x mais.
- Eco: `bfBus` agora tem delay com realimentacao (230 ms) + reverb de rua (cauda 2,8 s); vale para estouros, alivio e flutter.
- Camera externa mais perto: carro 0,62 -> 0,80, camera 0,22 -> 0,15 atras.

## 240 km/h, 6a marcha e empurrao crescente da turbina (dez/2026)
- `KMH=222` (sem pressao) e +8% com pressao cheia = 240 km/h; `GEARMAX=[50,82,115,152,195,240]`; alavanca H com 6a posicao; auto troca ate a 6a.
- `turboPush()`: aceleracao extra ~ pressao^2,2, quase sem perder forca com a velocidade (antes a aceleracao so caia). Medido: 0-100 em 4,8 s, 0-180 em 8 s, 0-240 em ~11 s; de 176 a 238 km/h em ~3 s com a pressao enchendo.
- Teste local a 240 km/h: 0 quadros com tile do mapa faltando.

## Pedal deslizante (dez/2026)
- Botao do acelerador vira pedal analogico: posicao vertical do dedo = nivel (25% no topo ... 100% embaixo), da para deslizar com o carro andando; preenchimento verde mostra o nivel. Teclado: seta/W = fundo, Q = suave (40%).
- `PD` (pe suavizado) escala aceleracao (PD^0,55), pressao da turbina (PD^1,6) e giro/som (`thr`). Teste, 8 s: 32% -> 53 km/h, 54% -> 86, 76% -> 137, 100% -> 180.

## Som do motor: troca de marcha, pisadinhas e marcha lenta (dez/2026)
- Base: `vtec.mp3` (giro cai ~35% na troca e volta, batida no engate ~4,4 s) e `my_96_civic.mp3` (pisadinhas e queda lenta do giro).
- `f_shift2` (batida do engate, cortada do vtec) toca quando a embreagem volta (+0,26 s); o som do motor cai a 45% (nao some) e o giro cai mais devagar na troca. `f_blip` (reducao) usa um pedaco da pisadinha (`rev_a`).
- Pisadinhas com carro parado: `rev_a`/`rev_b` conforme o nivel do pedal; giro parado segue o pedal e cai devagar (~0,8 s). Motor sintetico abaixa enquanto toca.
- Marcha lenta nova `idle2`: laco periodico feito da introducao do my_96_civic (so 0,2 s de audio limpo: qualidade limitada), com leve oscilacao; mistura com a antiga. Tudo com corpo (+graves, saturacao leve) e volume igualado.

## Pisadinha organica, marcha lenta 3 e pedal comprido (dez/2026)
- `rev_a`/`rev_b` esticados 1,45x (WSOLA, mantem o tom), entrada lenta e cauda longa; o motor sintetico volta em curva S (`duckK`) enquanto a pisadinha some, e o giro parado sobe com taxa 4/s -> a pisadinha vira aceleracao continua nas fatias do motor.
- Marcha lenta `idle3`: cauda natural da queda de giro do my_96_civic (1,40-2,20 s) com tom achatado em 54 Hz, laco com emenda de 150 ms; antiga `idle` caiu para 12%. `idle2` removida.
- Pedal do acelerador ocupa a coluna direita inteira (3 linhas); freio, freio de mao e nitro na coluna esquerda.

## Lenta irregular e pisadinha grossa->fina (dez/2026)
- Lenta com combustao irregular: duas vozes do `idle3` (offsets e tons diferentes), cada uma com passeio aleatorio suave de volume (+-42%) e tom (+-1,4%), rajadas a cada 0,45-2,7 s e uma emissao de escape baixinha (f_bf) a cada 2,5-7 s. Antiga `idle` desligada. Saida parada varia de RMS 0,11 a 0,31 (antes constante ~0,17).
- Pisadinha: tom desliza de 0,68x a 1,1x (grosso -> fino) enquanto o trecho e tocado; motor volta em curva S a partir de 25%.

## Teste do motor VTEC, lenta viva e arrancada (dez/2026)
- Botao novo `tvt` (icone de V) liga/desliga a VERSAO DE TESTE: 5 fatias do `vtec.mp3` (`v0..v4`, tom achatado 96-125 Hz, rpm = tom x 52,5) substituem as fatias antigas de ~4000 a ~7300 rpm; desligado = motor anterior intacto.
- Giro parado oscila com a combustao (medido 886-918, agora faixa maior ~840-950). Arrancada: o giro patina na embreagem (max(giro da marcha, pedal)) em vez de cair, e o som segue grosso ate a troca.

## Carros do transito = os 4 carros enviados (dez/2026)
- Recortes das folhas (RX-7 amarelo e 3 Skylines: prata, azul, cinza), 8 angulos cada, fundo removido, em `img/trafego-carros.png` (atlas 2048x448). Rumo 6 (3/4 traseira esq.) usa o 06 espelhado, porque na folha 04 e 06 mostram o mesmo lado.
- `World3D.sprite()`: billboards texturizados com profundidade (predios tapam carros); `trafego.js` escolhe o angulo pela posicao da camera em relacao ao carro (8 setores de 45 graus). Tamanho real: RX-7 4,3 m, Skylines 4,6 m. Luz de freio acesa so quando freando; sem farois acesos nos sprites.
- Se o atlas nao carregar, volta as caixas antigas.

## Cockpit 2 (imagens do Samuel, sem redesenhar)
- Painel = d872c2b8 (vidros transparentes, ponteiros pintados removidos); o que estava escondido atras do volante vem do painel sem volante e39760e8 (registrado, pixels reais).
- Volante = 4e8d0108 girando; maos retas = e267795d (palma por tras do aro, dedos na frente); poses de esterçar = f68ef4a2 (esquerda) e d1760c46 (direita); mao aberta = 5a794b9f (batida); indicador = 653def8c (botoes do painel); cambio = dfb5ca0d; pedais = c61e9528; pes = 3da8fc30.
- Parado: cabine e cena tremem/balancam pelo motor (mais forte com rpm). Pes/pedais seguem acelerador, freio e embreagem (troca de marcha).
- Pendente de aprovacao dele: 6a marcha no cambio (arte tem 5+R), mapa dos botoes que o indicador aponta (th, ti, to sao palpites).
- Gerador: ferramentas/arte2d/preparar_cockpit2.py (img/cockpit2/).
- Visao interna: janela vertical do painel subiu (35 px) e a camera olha mais para baixo (horizonte dentro do para-brisa) para ver a rua; antes so aparecia ceu/predios.
- Direcao: volta ao sistema antigo (mao segue o aro, braco estica) usando os frames novos: retas (e267795d) ate ~30 graus e poses de esterçar (f68ef4a2 / d1760c46) que continuam seguindo o aro ate ~57 graus. Maos sempre por cima do aro. Mao do indicador agora e a ESQUERDA.

## Cockpit: mãos grudadas e câmera sem inclinação
- Mãos giram (roll) junto com o ângulo do volante e seguem o aro; braço estica do ombro fixo (limbDraw).
- Câmera interna volta à altura normal; visibilidade da rua por deslocamento de lente vertical (`cam.sh`, world3d.js), sem inclinar o carro.
- Mãos v2: cada sprite de braço separado em braço (_a, estica do ombro fixo até o pulso) e mão (_h, luva+relógio, gira rígida com o volante por cima do aro). Script: ferramentas/arte2d/separar_maos.py.

## A pé + carro parado em sprite + motor (15/12)
- Personagem a pé: sprites dele (costas/perfil/frente) no atlas img/trafego-carros.png (linhas abaixo dos carros NPC); ciclo de caminhada por ângulo da câmera (hoje a câmera fica atrás: usa as costas). Blocos só como reserva.
- Honda laranja parado: 8 vistas + estados porta aberta / capô aberto (vista traseira 3/4 esquerda) e capô aberto (frente). Outros ângulos com capô aberto ainda caem na vista normal (faltam sprites).
- Botões: porta (P), capô (K), lupa (V) perto do carro. Lupa mostra img/motor.jpg com tremor e rpm; acelerar = pedal.
- Motor ligado parado: rpm oscila + aceleradinhas aleatórias; áudio estéreo (pan/volume/filtro por distância e direção; capô aberto = mais grave, mais presença e saturação "sujo").
- Ferramenta: ferramentas/arte2d/montar_atlas_atores.py (usa ferramentas/arte2d/_atlas_base.png = atlas original só dos NPC).
