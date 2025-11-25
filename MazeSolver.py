from queue import PriorityQueue
from PIL import Image, ImageDraw
import random
from tkinter import Tk, Label, Button, filedialog, messagebox,StringVar, Radiobutton, Frame, Entry
from PIL import Image, ImageTk

class StackFrontier():

    def __init__(self):
        self.frontier = []

    def add(self, PuzzleState):
        self.frontier.append(PuzzleState)

    def contains_state(self, state):
        return any(PuzzleState.board == state for PuzzleState in self.frontier)

    def empty(self):
        return len(self.frontier) == 0

    def remove(self):
        if self.empty():
            raise Exception("empty frontier")
        else:
            PuzzleState = self.frontier[-1]
            self.frontier = self.frontier[:-1]
            return PuzzleState

class QueueFrontier(StackFrontier):

    def remove(self):
        if self.empty():
            raise Exception("empty frontier")
        else:
            PuzzleState = self.frontier[0]
            self.frontier = self.frontier[1:]
            return PuzzleState

class PuzzleState:
    def __init__(self, board, parent=None, g=0, heuristic=0):
        self.board = board
        self.parent = parent
        self.g = g  # Cost from start to current node
        self.heuristic = heuristic  # Estimated cost from current node to goal

    def f(self):
        return self.g + self.heuristic

    def __lt__(self, other):
        return self.f() < other.f()

def generate_neighbors(state, goal, heuristic_fun):
    neighbors = []
    for action, new_board in app.maze.neighbors(state.board):
        new_state = PuzzleState(new_board, state, state.g + 1, heuristic_fun(new_board, goal))
        neighbors.append(new_state)
    return neighbors

def reconstruct_path(state):
    path = []
    while state.parent is not None:
        path.append(state.board)
        state = state.parent
    path.reverse()
    return path

def manhattan_distance(current, goal):
    return abs(current[0] - goal[0]) + abs(current[1] - goal[1])

class Maze:

    def __init__(self, filename=None, generate=False, height=10, width=10):
        if generate:
            self.height = height
            self.width = width
            self.generate_maze()
        else:
            if filename is None:
                raise ValueError("A filename must be provided if not generating a maze.")
            with open(filename) as f:
                contents = f.read()

            if contents.count("A") != 1:
                raise Exception("maze must have exactly one start point")
            if contents.count("B") != 1:
                raise Exception("maze must have exactly one goal")

            contents = contents.splitlines()
            self.height = len(contents)
            self.width = max(len(line) for line in contents)

            self.walls = []
            for i in range(self.height):
                row = []
                for j in range(self.width):
                    try:
                        if contents[i][j] == "A":
                            self.start = (i, j)
                            row.append(False)
                        elif contents[i][j] == "B":
                            self.goal = (i, j)
                            row.append(False)
                        elif contents[i][j] == " ":
                            row.append(False)
                        else:
                            row.append(True)
                    except IndexError:
                        row.append(False)
                self.walls.append(row)

        self.solution = None
        self.explored = set()

    def generate_maze(self):
        # Initialize the grid with all walls
        self.walls = [[True for _ in range(self.width)] for _ in range(self.height)]

        # Start with a random cell in the maze
        start_x, start_y = random.randint(0, self.height - 1), random.randint(0, self.width - 1)
        self.walls[start_x][start_y] = False

        # Initialize the frontier list with the neighbors of the start cell
        frontier = []
        self.add_neighbors_to_frontier(start_x, start_y, frontier)

        # Process the frontier list with a combination of Prim's and DFS
        while frontier:
            cell = random.choice(frontier)
            frontier.remove(cell)
            x, y = cell

            maze_neighbors = self.get_maze_neighbors(x, y)
            if len(maze_neighbors) > 0:
                nx, ny = random.choice(maze_neighbors)
                self.walls[x][y] = False
                self.walls[(x + nx) // 2][(y + ny) // 2] = False
                self.add_neighbors_to_frontier(x, y, frontier)

        # Place start (A) and goal (B) points on valid paths
        self.start = self.place_point_on_path()
        self.goal = self.place_point_on_path()

        while self.start == self.goal or manhattan_distance(self.start, self.goal) < min(self.height, self.width) // 2:
            self.goal = self.place_point_on_path()

        self.walls[self.start[0]][self.start[1]] = False
        self.walls[self.goal[0]][self.goal[1]] = False

    def add_neighbors_to_frontier(self, x, y, frontier):
        for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.height and 0 <= ny < self.width and self.walls[nx][ny]:
                frontier.append((nx, ny))

    def get_maze_neighbors(self, x, y):
        neighbors = []
        for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.height and 0 <= ny < self.width and not self.walls[nx][ny]:
                neighbors.append((nx, ny))
        return neighbors

    def place_point_on_path(self):
        while True:
            x, y = random.randint(0, self.height - 1), random.randint(0, self.width - 1)
            if not self.walls[x][y]:
                return (x, y)

    def print(self):
        solution = self.solution if self.solution is not None else None
        print()
        for i, row in enumerate(self.walls):
            for j, col in enumerate(row):
                if col:
                    print("█", end="")
                elif (i, j) == self.start:
                    print("A", end="")
                elif (i, j) == self.goal:
                    print("B", end="")
                elif solution is not None and (i, j) in solution:
                    print("*", end="")
                elif (i, j) in self.explored:
                    print(".", end="")
                else:
                    print(" ", end="")
            print()
        print()

    def neighbors(self, state):
        row, col = state
        candidates = [
            ("up", (row - 1, col)),
            ("down", (row + 1, col)),
            ("left", (row, col - 1)),
            ("right", (row, col + 1))
        ]

        result = []
        for action, (r, c) in candidates:
            if 0 <= r < self.height and 0 <= c < self.width and not self.walls[r][c]:
                result.append((action, (r, c)))
        return result

    def solve_with_algorithm(self, algorithm):
        path, explored = algorithm(self.start, self.goal, manhattan_distance)
        self.solution = path
        self.explored = explored  # Store explored nodes
        return path
    
    def output_image(self, filename, show_solution=True, show_explored=False):
        cell_size = 50
        cell_border = 2

        img = Image.new(
            "RGBA",
            (self.width * cell_size, self.height * cell_size),
            "black"
        )
        draw = ImageDraw.Draw(img)

        solution = self.solution if self.solution is not None else None
        for i, row in enumerate(self.walls):
            for j, col in enumerate(row):
                if col:
                    fill = (40, 40, 40)
                elif (i, j) == self.start:
                    fill = (255, 0, 0)
                elif (i, j) == self.goal:
                    fill = (0, 171, 28)
                elif solution is not None and show_solution and (i, j) in solution:
                    fill = (220, 235, 113)
                elif show_explored and (i, j) in self.explored:
                    fill = (212, 97, 85)
                else:
                    fill = (237, 240, 252)

                draw.rectangle(
                    ([(j * cell_size + cell_border, i * cell_size + cell_border),
                      ((j + 1) * cell_size - cell_border, (i + 1) * cell_size - cell_border)]),
                    fill=fill
                )


            

        img.save(filename)

class GeneticAlgorithm:
    def __init__(self, maze, population_size=None, mutation_rate=0.01, max_generations=1000):
        self.maze = maze
        if population_size:
            self.population_size = population_size
        else:
            self.population_size = max(maze.height * maze.width * 100, 100)
         
        self.mutation_rate = mutation_rate
        self.max_generations = max_generations

    def random_path(self):
        path = []
        current = self.maze.start
        visited = set()  # Keep track of visited positions
        visited.add(current)
        
        while current != self.maze.goal:
            neighbors = self.maze.neighbors(current)
            unvisited_neighbors = [n for n in neighbors if n[1] not in visited]
            
            if not unvisited_neighbors:
                break
            
            action, new_pos = random.choice(unvisited_neighbors)
            path.append(new_pos)
            current = new_pos
            visited.add(current) 
        if current != self.maze.goal:
            return None 
        return path

    def fitness(self, path):
        if not path:
            return float('inf')
        distance = manhattan_distance(path[-1], self.maze.goal)
        return distance + len(path)

    def selection(self, population):
        sorted_population = sorted(population, key=lambda x: self.fitness(x))
        return sorted_population[:self.population_size // 2]

    def crossover(self, parent1, parent2):
        cut = random.randint(0, min(len(parent1), len(parent2)))
        child1 = parent1[:cut] + parent2[cut:]
        child2 = parent2[:cut] + parent1[cut:]
        return child1, child2

    def mutate(self, path):
        if random.random() < self.mutation_rate:
            if path:
                idx = random.randint(0, len(path) - 1)
                neighbors = self.maze.neighbors(path[idx])
                if neighbors:
                    action, new_pos = random.choice(neighbors)
                    path[idx] = new_pos
        return path

    def run(self):
        population = []
        for _ in range(self.population_size):
            path = self.random_path()
            if path:
                population.append(path)
            else:
                # If random_path failed to find a valid path, try again
                # Or handle it appropriately based on your needs
                population.append([])  # Add an empty path or handle differently

        best_path = min(population, key=lambda x: self.fitness(x)) if population else None
        
        for generation in range(self.max_generations):
            selected = self.selection(population)
            next_generation = []
            while len(next_generation) < self.population_size:
                parents = random.sample(selected, 2)
                child1, child2 = self.crossover(parents[0], parents[1])
                next_generation.append(self.mutate(child1))
                next_generation.append(self.mutate(child2))

            population = next_generation
            best_in_population = min(population, key=lambda x: self.fitness(x))
            if self.fitness(best_in_population) < self.fitness(best_path):
                best_path = best_in_population
            
            print(f"Generation {generation + 1}: Best path length: {len(best_path)} Fitness: {self.fitness(best_path)}")

            if self.maze.goal in best_path:
                print("Goal reached!")
                return best_path
        
        raise Exception("No solution")

def solve_dfs(start, goal, heuristic_func):
    """Finds a solution to maze using Depth-First Search, if one exists."""

    # Initialize frontier to just the starting position
    start_state = PuzzleState(board=start, parent=None, g=0, heuristic=heuristic_func(start, goal))
    frontier = StackFrontier()
    frontier.add(start_state)

    # Initialize an empty explored set
    explored = set()

    # Keep looping until solution found
    while True:
        # If nothing left in frontier, then no path
        if frontier.empty():
            raise Exception("No solution")

        # Choose a PuzzleState from the frontier
        current_state = frontier.remove()

        # If current_state is the goal, then we have a solution
        if current_state.board == goal:
            return reconstruct_path(current_state), explored

        # Mark current_state as explored
        explored.add(current_state.board)

        # Add neighbors to frontier
        for neighbor in generate_neighbors(current_state, goal, heuristic_func):
            if not frontier.contains_state(neighbor.board) and neighbor.board not in explored:
                frontier.add(neighbor)

def solve_bfs(start, goal, heuristic_func):
    """Finds a solution to maze using Breadth-First Search, if one exists."""

    # Initialize frontier to just the starting position
    start_state = PuzzleState(board = start, parent = None, g=0)
    frontier = QueueFrontier()
    frontier.add(start_state)

    # Initialize an empty explored set
    explored = set()

    # Keep looping until solution found
    while True:
        # If nothing left in frontier, then no path
        if frontier.empty():
            raise Exception("No solution")

        # Choose a PuzzleState from the frontier
        current_state = frontier.remove()

        # If current_state is the goal, then we have a solution
        if current_state.board == goal:
            return reconstruct_path(current_state), explored

        # Mark current_state as explored
        explored.add(current_state.board)

        # Add neighbors to frontier
        for neighbor in generate_neighbors(current_state, goal, heuristic_func):
            if not frontier.contains_state(neighbor.board) and neighbor.board not in explored:
                frontier.add(neighbor)

def a_star_search(start, goal, heuristic_func):
    """Finds a solution to the maze using A* search."""
    frontier = PriorityQueue()
    start_state = PuzzleState(board=start, parent=None, g=0, heuristic=heuristic_func(start, goal))
    frontier.put(start_state)
    explored = set()
    
    if frontier.empty():
            raise Exception("No solution")

    while not frontier.empty():
        current_state = frontier.get()

        # If current_state is the goal, then we have a solution
        if current_state.board == goal:
            return reconstruct_path(current_state), explored

        # Mark current_state as explored
        explored.add(current_state.board)

        # Add neighbors to frontier
        for neighbor in generate_neighbors(current_state, goal, heuristic_func):
            if neighbor.board not in explored and not any(n.board == neighbor.board and n.g + n.heuristic <= neighbor.g + neighbor.heuristic for n in frontier.queue):
                frontier.put(neighbor)

    return None



def genetic_algorithm_solver(start, goal, heuristic_fun):
    ga = GeneticAlgorithm(app.maze)
    best_path = ga.run()
    return best_path, None


class MazeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Maze Solver")
        
        # Create the maze object (replace with actual path)
        self.file_button = Button(root, text="Choose Maze File", command=self.load_maze_file)
        self.file_button.pack(pady=10)
        self.maze = None

        # Title label
        self.title_label = Label(root, text="Project 3: Maze", font=("Helvetica", 24))
        self.title_label.pack(pady=10)
        
        # Maze image display (initially empty)
        self.image_label = Label(root)
        self.image_label.pack(pady=10)

        # Option to select algorithm
        self.algorithm_label = Label(root, text="Choose Algorithm", font=("Helvetica", 16))
        self.algorithm_label.pack(pady=5)
        
        self.algorithm_var = StringVar(value="BFS")
        self.algorithms = ["BFS", "DFS", "Heuristic Search (A*)", "Genetic Algorithm"]
        for alg in self.algorithms:
            Radiobutton(root, text=alg, variable=self.algorithm_var, value=alg).pack(anchor="w")
        
        # Solve Maze button
        try:
            self.enter_button = Button(root, text="Solve Maze", command=self.solve_maze, font=("Helvetica", 16), bg="lightblue")
        except Exception as e:
                if str(e) == "No solution":
                    messagebox.showerror("Error", f"Failed to solve maze: {e}")
                else:
                    messagebox.showerror("Error", f"An error occurred: {e}")
        self.enter_button.pack(pady=10)

        # Generate Maze section
        self.generate_label = Label(root, text="Or Generate a New Maze", font=("Helvetica", 16))
        self.generate_label.pack(pady=10)

        self.size_frame = Frame(root)
        self.size_frame.pack(pady=5)

        self.height_label = Label(self.size_frame, text="Height:")
        self.height_label.grid(row=0, column=0)
        self.height_entry = Entry(self.size_frame)
        self.height_entry.grid(row=0, column=1)

        self.width_label = Label(self.size_frame, text="Width:")
        self.width_label.grid(row=1, column=0)
        self.width_entry = Entry(self.size_frame)
        self.width_entry.grid(row=1, column=1)

        self.generate_button = Button(root, text="Generate Maze", command=self.generate_maze, font=("Helvetica", 16), bg="lightgreen")
        self.generate_button.pack(pady=10)
    
    def load_maze_file(self):
        # Open a file dialog to choose the .txt file
        file_path = filedialog.askopenfilename(
            title="Select Maze File",
            filetypes=[("Text Files", "*.txt")]
        )
        
        if file_path:
            try:
                # Create the maze object with the selected file
                self.maze = Maze(file_path)
                self.maze.output_image("maze.png")
                self.update_maze_display("maze.png") 
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load maze: {e}")
        else:
            messagebox.showwarning("No File Selected", "Please select a maze file.")
        
    def update_maze_display(self, image_path):
        """Updates the maze display with the provided image."""
        img = Image.open(image_path)
        img = img.resize((400, 400), Image.Resampling.LANCZOS)
        img = ImageTk.PhotoImage(img)
        self.image_label.config(image=img)
        self.image_label.image = img

    
    def solve_maze(self):
        """Solves the maze using the selected algorithm."""
        selected_algorithm = self.algorithm_var.get()
        try:
            if selected_algorithm == "BFS":
                    self.maze.solve_with_algorithm(solve_bfs)
                    showexplored = True            
            elif selected_algorithm == "DFS":
                self.maze.solve_with_algorithm(solve_dfs)
                showexplored = True            
            elif selected_algorithm == "Heuristic Search (A*)":
                self.maze.solve_with_algorithm(a_star_search)
                showexplored = True            
                                    
            elif selected_algorithm == "Genetic Algorithm":
                print("select")
                self.maze.solve_with_algorithm(genetic_algorithm_solver)
                print("done")
                showexplored = False  
        except Exception as e:
                messagebox.showerror("Error", f"Failed to solve maze")  
                print(e)      
            
        self.maze.output_image("solution.png", show_explored=showexplored)
        self.update_maze_display("solution.png")
    
    def generate_maze(self):
        """Generates a new maze with the specified dimensions."""
        try:
            height = int(self.height_entry.get())
            width = int(self.width_entry.get())

            if height > 100 or width > 100:
                messagebox.showerror("Input Error", "Height and width cannot exceed 100.")
                return

            self.maze = Maze(generate=True, height=height, width=width)
            self.maze.output_image("maze.png")
            self.update_maze_display("maze.png")
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid dimensions for height and width.")
            
    
if __name__ == "__main__":
    root = Tk()
    app = MazeApp(root)
    root.mainloop()