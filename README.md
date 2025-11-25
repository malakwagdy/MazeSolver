# Maze Solver

A Python application that solves mazes using multiple search algorithms with a graphical user interface. The project supports loading maze files, generating random mazes, and visualizing solutions using different pathfinding algorithms.

## Features

- **Multiple Search Algorithms**: Choose from four different algorithms to solve mazes:
  - **BFS (Breadth-First Search)**: Explores all nodes at the current depth before moving to the next level
  - **DFS (Depth-First Search)**: Explores as far as possible along each branch before backtracking
  - **A* (Heuristic Search)**: Uses Manhattan distance heuristic to find optimal paths efficiently
  - **Genetic Algorithm**: Evolutionary approach to finding solutions

- **Maze Generation**: Automatically generate random mazes with customizable dimensions (up to 100x100)

- **Visualization**: Visual representation of:
  - Maze structure (walls, start point, goal)
  - Solution path (highlighted in yellow)
  - Explored nodes (highlighted in red for BFS/DFS/A*)

- **File Support**: Load mazes from text files with a simple format

## Requirements

- Python 3.x
- Pillow (PIL) - for image processing and visualization
- tkinter - usually comes pre-installed with Python

## Installation

1. Clone or download this repository

2. Install the required dependencies:
   ```bash
   pip install Pillow
   ```

   Note: If `tkinter` is not available on your system, install it:
   - **Ubuntu/Debian**: `sudo apt-get install python3-tk`
   - **macOS**: Usually pre-installed
   - **Windows**: Usually pre-installed

## How to Run

1. Navigate to the project directory:
   ```bash
   cd MazeSolver
   ```

2. Run the application:
   ```bash
   python MazeSolver.py
   ```

3. The GUI window will open, allowing you to interact with the maze solver.

## How to Use

### Option 1: Load an Existing Maze File

1. Click the **"Choose Maze File"** button
2. Select a `.txt` file containing your maze
3. The maze will be displayed in the window
4. Select your preferred algorithm from the radio buttons
5. Click **"Solve Maze"** to find and visualize the solution

### Option 2: Generate a New Maze

1. Enter the desired **Height** and **Width** (maximum 100x100)
2. Click **"Generate Maze"** to create a random maze
3. Select your preferred algorithm
4. Click **"Solve Maze"** to find and visualize the solution

### Maze File Format

If you want to create your own maze file, use the following format:

- Use `#` or any character to represent walls
- Use ` ` (space) to represent open paths
- Use `A` to mark the start point (exactly one required)
- Use `B` to mark the goal point (exactly one required)

Example maze file (`maze.txt`):
```
##########
#A       #
#  ##### #
#  #   # #
#  # # # #
#    #   #
######  B#
##########
```

## How It Works

### Search Algorithms

1. **BFS (Breadth-First Search)**: Uses a queue to explore nodes level by level, guaranteeing the shortest path in unweighted graphs.

2. **DFS (Depth-First Search)**: Uses a stack to explore nodes deeply before backtracking. May not find the shortest path but is memory efficient.

3. **A* Search**: Combines the cost to reach a node (g) with a heuristic estimate to the goal (h). Uses Manhattan distance as the heuristic to efficiently find optimal paths.

4. **Genetic Algorithm**: Uses evolutionary principles:
   - Creates a population of random paths
   - Selects the fittest paths (shortest distance to goal)
   - Crosses over parent paths to create children
   - Mutates paths randomly
   - Evolves over generations to find solutions

### Maze Generation

The maze generator uses a combination of Prim's algorithm and Depth-First Search:
- Starts with a grid of walls
- Randomly selects cells and carves paths
- Ensures the start (A) and goal (B) are placed on valid paths with sufficient distance between them

### Visualization

- **Red**: Start point (A)
- **Green**: Goal point (B)
- **Dark Gray**: Walls
- **Light Gray**: Open paths
- **Yellow**: Solution path
- **Red/Pink**: Explored nodes (shown for BFS/DFS/A*)

## Output Files

The application generates two image files:
- `maze.png`: The original maze (or generated maze)
- `solution.png`: The maze with the solution path highlighted

## Troubleshooting

- **"No solution" error**: The maze may not have a valid path from A to B, or the genetic algorithm may need more generations
- **GUI not opening**: Ensure tkinter is installed on your system
- **Image display issues**: Make sure Pillow is properly installed

## Example Usage

1. Run the application: `python MazeSolver.py`
2. Click "Generate Maze"
3. Enter height: `20`, width: `20`
4. Click "Generate Maze"
5. Select "Heuristic Search (A*)"
6. Click "Solve Maze"
7. View the solution path highlighted in yellow!
