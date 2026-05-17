LEFT = 0
TOP = 1
RIGHT = 2 
BOTTOM = 3


#original_directions = [(TOP, 2), (RIGHT,1), (TOP,1), (RIGHT,1), (TOP,1), (RIGHT,1), (TOP,1), (RIGHT,1), (TOP,1), (RIGHT,1), (TOP,1), (RIGHT, 1), (TOP,1)]

#solution_offset_1 = [  (TOP, 3), (RIGHT,1), (TOP,1), (RIGHT,1), (TOP,1), (RIGHT,1), (TOP,1), (RIGHT,1), (TOP,1), (RIGHT,1), (TOP,1), (RIGHT, 2)]

#solution_offset_2 = [  (TOP, 4), (RIGHT,1), (TOP,1), (RIGHT,1), (TOP,1), (RIGHT,1), (TOP,1), (RIGHT,1), (TOP,1), (RIGHT,1), (TOP,1), (RIGHT, 3)]


real_world_example = [(0, 588), (1, 203), (0, 175)]
real_world_example2 = [(0, 588), (1, 203), (0, 175)]

original_directions = real_world_example


new_directions = original_directions[:]
offset = 100
for i in range(len(original_directions)-1):

    current_dir = new_directions[i][0]
    next_dir = new_directions[i+1][0]

    current_steps = new_directions[i][1]
    next_steps = new_directions[i+1][1]

    #print(f"current_dir: {current_dir}, current_steps: {current_steps}, next_dir: {next_dir}, next_steps: {next_steps}")

    if (current_dir-1)%4 == next_dir: 
        new_directions[i] = (current_dir, current_steps-offset)
        new_directions[i+1] = (next_dir, next_steps-offset)

    elif (current_dir+1)%4 == next_dir: 
        new_directions[i] = (current_dir, current_steps+offset)
        new_directions[i+1] = (next_dir, next_steps+offset)

print(new_directions)