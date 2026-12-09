# Run only in a disposable creative world as a player.
gamerule doDaylightCycle false
gamerule doWeatherCycle false
gamerule doMobSpawning false
time set 6000
weather clear
fill -6 79 -4 6 79 9 minecraft:smooth_stone
fill -3 80 5 -3 82 5 minecraft:copper_block
fill -2 80 5 -2 82 5 mqdkart:alloy_panel
fill -1 80 5 -1 82 5 mqdkart:alloy_lamp
fill 0 80 5 0 82 5 minecraft:exposed_copper
fill 1 80 5 1 82 5 minecraft:stone_bricks
fill -4 80 5 -4 82 5 minecraft:iron_block
fill 2 80 5 2 82 5 minecraft:copper_bulb[lit=true]
fill 3 80 5 3 82 5 minecraft:redstone_lamp[lit=true]
kill @e[tag=mqdkart_sample]
summon minecraft:fox 2.5 80 4.0 {Tags:["mqdkart_sample"],NoAI:1b,Silent:1b,Rotation:[180.0f,0.0f]}
summon minecraft:item 0.5 80.45 3.5 {Tags:["mqdkart_sample"],NoGravity:1b,PickupDelay:32767s,Age:-32768s,Item:{id:"mqdkart:alloy",count:1}}
item replace entity @s hotbar.0 with mqdkart:alloy
item replace entity @s hotbar.1 with minecraft:iron_ingot
item replace entity @s hotbar.2 with minecraft:copper_ingot
tp @s 0.5 80 -1.5 0 4
