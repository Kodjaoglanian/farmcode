# Idle Gerencial (Protótipo)

Jogo idle de gerenciamento inspirado em estrutura de botões/menus (Idle Pixel) e evolução numérica/administrativa (Brasfoot). Totalmente offline, sem mapa ou movimentação, focado em números, barras e timers.

## Funcionalidades
- Recursos automáticos por setores (Farm, Mine, Forest)
- Upgrades e multiplicadores gerais
- Crafting simples com tempo
- Mercado com variação de preços, compra/venda
- Eventos aleatórios que alteram produção temporariamente
- Missões diárias e conquistas
- Salvamento automático (a cada ~60s) e manual (tecla S)

## Requisitos
Python 3.10+
```
pip install -r requirements.txt
```

## Executar
```
python src/game.py
```

## Gerar executável (.exe) com PyInstaller (Windows PowerShell)
Instale pyinstaller se não tiver:
```
pip install pyinstaller
pyinstaller --onefile --noconsole src/game.py -n idle_gerencial
```
O executável ficará em `dist/idle_gerencial.exe`.

## Salvamento
Arquivo JSON `farm_manager_save.json` é criado na pasta raiz.

## Controles
- Clique nas abas para navegar.
- S: salvar manual.
- ESC: sair.

## Próximos passos sugeridos
- Balanceamento de curvas de custo.
- Adicionar sistema de habilidades passivas separado de upgrades.
- Implementar prestige/reset com bônus permanentes.
- Melhorar layout e responsividade.
- Adicionar som e opções de volume.

