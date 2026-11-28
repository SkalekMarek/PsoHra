window.PSOHRA_PLAYER = {
  "sheet": "assets/salon/player/groomer.png",
  "width": 48,
  "height": 56,
  "anchor": [
    24,
    51
  ],
  "directions": [
    "south",
    "west",
    "east",
    "north"
  ],
  "motions": [
    "idle",
    "walk",
    "carryIdle",
    "carryWalk",
    "wash",
    "dryer",
    "nailClip",
    "furTrim"
  ],
  "frames": 4,
  "carry": {
    "south": [
      14,
      -8
    ],
    "west": [
      -16,
      -8
    ],
    "east": [
      16,
      -8
    ],
    "north": [
      -16,
      -12
    ]
  },
  "carryDogFacing": {
    "south": "east",
    "west": "west",
    "east": "east",
    "north": "west"
  },
  "carryDogBehind": [
    "north"
  ],
  "carryOverlay": "assets/salon/player/groomer-carry-front.png"
};
