This Xmas example is a simple math-only game built on top of the `fifty_fifty` template.

Bet modes:
- base       : 1x
- superbase  : 10x
- freespins  : 100x (buy bonus)

Spin outcomes are generated from:
- Symbols:    0.1, 0.2, 0.3, 0.4, 0.5, 1, 2, 4, 8, 12, 20, 25, 50, 75, 100
- Multipliers: 2x, 4x, 6x, 10x, 12x, 15x, 25x, 50x, 100x, 250x, 500x, 1000x

Each spin:
- randomly picks one symbol and one multiplier
- multiplies them together
- clamps the result at a maximum win of 10,000x

Freespins:
- 1x scatter-equivalent trigger from a paid spin awards 7 free spins (handled via math probabilities)
- during freespins, each spin can retrigger +3 extra free spins

Run the game locally with:
- python run.py


