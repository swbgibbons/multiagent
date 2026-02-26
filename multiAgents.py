# multiAgents.py
# --------------
# Licensing Information:  You are free to use or extend these projects for
# educational purposes provided that (1) you do not distribute or publish
# solutions, (2) you retain this notice, and (3) you provide clear
# attribution to UC Berkeley, including a link to http://ai.berkeley.edu.
# 
# Attribution Information: The Pacman AI projects were developed at UC Berkeley.
# The core projects and autograders were primarily created by John DeNero
# (denero@cs.berkeley.edu) and Dan Klein (klein@cs.berkeley.edu).
# Student side autograding was added by Brad Miller, Nick Hay, and
# Pieter Abbeel (pabbeel@cs.berkeley.edu).


from util import manhattanDistance
from game import Directions
import random, util

from game import Agent
from pacman import GameState

class ReflexAgent(Agent):
    """
    A reflex agent chooses an action at each choice point by examining
    its alternatives via a state evaluation function.

    The code below is provided as a guide.  You are welcome to change
    it in any way you see fit, so long as you don't touch our method
    headers.
    """


    def getAction(self, gameState: GameState):
        """
        You do not need to change this method, but you're welcome to.

        getAction chooses among the best options according to the evaluation function.

        Just like in the previous project, getAction takes a GameState and returns
        some Directions.X for some X in the set {NORTH, SOUTH, WEST, EAST, STOP}
        """
        # Collect legal moves and successor states
        legalMoves = gameState.getLegalActions()

        # Choose one of the best actions
        scores = [self.evaluationFunction(gameState, action) for action in legalMoves]
        bestScore = max(scores)
        bestIndices = [index for index in range(len(scores)) if scores[index] == bestScore]
        chosenIndex = random.choice(bestIndices) # Pick randomly among the best


        "Add more of your code here if you want to"

        return legalMoves[chosenIndex]

    def evaluationFunction(self, currentGameState: GameState, action):

    # Useful information you can extract from a GameState (pacman.py)
        successorGameState = currentGameState.generatePacmanSuccessor(action)
        newPos = successorGameState.getPacmanPosition()
        newFood = successorGameState.getFood()
        newGhostStates = successorGameState.getGhostStates()
        newScaredTimes = [ghostState.scaredTimer for ghostState in newGhostStates]
        gPos = [ghostState.getPosition() for ghostState in newGhostStates]
        gDist = [manhattanDistance(newPos, gp) for gp in gPos]

        "*** YOUR CODE HERE ***"

        # print(newFood.asList())
        #print(newScaredTimes)
        #print(gDist)
        
        # print(newFood.asList())

        score = 20000

        foodDist = closestLine(newPos, newFood.asList())

        for i, d in enumerate(gDist):
            if newScaredTimes[i] == 0 and d == 0:
                score -= 10000
            elif newScaredTimes[i] <= d:
                score -= 20 / d
            
            else:
                score += 1/ d
        if len(newFood.asList()) == 0:
            score += 500
        else:
            fs = foodDist * 10
            fs += len(newFood.asList()) * 300
            score -= fs
        #print(action)
        #print(foodDist)
        #print(score)
        return score
    
def closestLine(pos, list):
    c = 10000
    for i in list:
        t = manhattanDistance(pos, i)
        if t < c:
            c = t
    return c



def scoreEvaluationFunction(currentGameState: GameState):
    """
    This default evaluation function just returns the score of the state.
    The score is the same one displayed in the Pacman GUI.

    This evaluation function is meant for use with adversarial search agents
    (not reflex agents).
    """
    return currentGameState.getScore()

class MultiAgentSearchAgent(Agent):
    """
    This class provides some common elements to all of your
    multi-agent searchers.  Any methods defined here will be available
    to the MinimaxPacmanAgent, AlphaBetaPacmanAgent & ExpectimaxPacmanAgent.

    You *do not* need to make any changes here, but you can if you want to
    add functionality to all your adversarial search agents.  Please do not
    remove anything, however.

    Note: this is an abstract class: one that should not be instantiated.  It's
    only partially specified, and designed to be extended.  Agent (game.py)
    is another abstract class.
    """

    def __init__(self, evalFn = 'scoreEvaluationFunction', depth = '2'):
        self.index = 0 # Pacman is always agent index 0
        self.evaluationFunction = util.lookup(evalFn, globals())
        self.depth = int(depth)

class MinimaxAgent(MultiAgentSearchAgent):
    """
    Your minimax agent (question 2)
    """

    def getAction(self, gameState: GameState):
        """
        Returns the minimax action from the current gameState using self.depth
        and self.evaluationFunction.

        Here are some method calls that might be useful when implementing minimax.

        gameState.getLegalActions(agentIndex):
        Returns a list of legal actions for an agent
        agentIndex=0 means Pacman, ghosts are >= 1

        gameState.generateSuccessor(agentIndex, action):
        Returns the successor game state after an agent takes an action

        gameState.getNumAgents():
        Returns the total number of agents in the game

        gameState.isWin():
        Returns whether or not the game state is a winning state

        gameState.isLose():
        Returns whether or not the game state is a losing state
        """
        "*** YOUR CODE HERE ***"
        def minimax(state, depth, agentIndex):
            if state.isWin() or state.isLose() or depth == 0:
                return self.evaluationFunction(state)
            numAgents = state.getNumAgents()

            # Pacman (MAX)
            if agentIndex == 0:
                bestValue = float('-inf')
                for action in state.getLegalActions(0):
                    successor = state.generateSuccessor(0, action)
                    value = minimax(successor, depth, 1)
                    bestValue = max(bestValue, value)
                return bestValue
            
            # Ghosts (MIN)
            else:
                bestValue = float('inf')
                nextAgent = agentIndex + 1

                for action in state.getLegalActions(agentIndex):
                    successor = state.generateSuccessor(agentIndex, action)

                    if nextAgent == numAgents:
                        value = minimax(successor, depth - 1, 0)
                    else:
                        value = minimax(successor, depth, nextAgent)

                    bestValue = min(bestValue, value)
                
                return bestValue
            
        bestScore = float('-inf')
        bestAction = None

        for action in gameState.getLegalActions(0):
            successor = gameState.generateSuccessor(0, action)
            value = minimax(successor, self.depth, 1)

            if value > bestScore:
                bestScore = value
                bestAction = action
        
        return bestAction

        util.raiseNotDefined()

class AlphaBetaAgent(MultiAgentSearchAgent):
    """
    Your minimax agent with alpha-beta pruning (question 3)
    """

    def getAction(self, gameState: GameState):
        """
        Returns the minimax action using self.depth and self.evaluationFunction
        """
        "*** YOUR CODE HERE ***"

        def alphaBeta(state, depth, agentIndex, alpha, beta):
            if state.isWin() or state.isLose() or depth == 0:
                return self.evaluationFunction(state)
            numAgents = state.getNumAgents()

            # pacman (MAX)
            if agentIndex == 0:
                value = float('-inf')

                for action in state.getLegalActions(0):
                    successor = state.generateSuccessor(0, action)
                    value = max(value, alphaBeta(successor, depth, 1, alpha, beta))

                    if value > beta:
                        return value
                    
                    alpha = max(alpha, value)
                    
                return value
            
            # ghost (MIN)
            else:
                value = float('inf')
                nextAgent =  agentIndex + 1
                for action in state.getLegalActions(agentIndex):
                    successor = state.generateSuccessor(agentIndex, action)

                    if nextAgent == numAgents:
                        score = alphaBeta(successor, depth - 1, 0, alpha, beta)
                    else:
                        score = alphaBeta(successor, depth, nextAgent, alpha, beta)

                    value = min(value, score)

                    # PRUNE
                    if value < alpha:
                        return value
                    
                    beta = min(beta, value)

                return value
            
        bestScore = float('-inf')
        bestAction = None
        alpha = float('-inf')
        beta = float('inf')

        for action in gameState.getLegalActions(0):
            successor = gameState.generateSuccessor(0, action)
            value = alphaBeta(successor, self.depth, 1, alpha, beta)

            if value > bestScore:
                bestScore = value
                bestAction = action

            alpha = max(alpha, bestScore)
            
        return bestAction
        util.raiseNotDefined()

class ExpectimaxAgent(MultiAgentSearchAgent):
    """
      Your expectimax agent (question 4)
    """

    def getAction(self, gameState: GameState):
        """
        Returns the expectimax action using self.depth and self.evaluationFunction

        All ghosts should be modeled as choosing uniformly at random from their
        legal moves.
        """
        "*** YOUR CODE HERE ***"
        def expectiMax(state, depth, agentIndex):
            if state.isWin() or state.isLose() or depth == 0:
                return self.evaluationFunction(state)
            
            numAgents = state.getNumAgents()

            # pacman (MAX)
            if agentIndex == 0:
                value = float('-inf')

                for action in state.getLegalActions(0):
                    successor = state.generateSuccessor(0, action)
                    value = max(value, expectiMax(successor, depth, 1))

                return value
            # ghosts (expectation)
            else:
                actions = state.getLegalActions(agentIndex)
                probability = 1.0 / len(actions)
                total = 0
                nextAgent = agentIndex + 1
    

                for action in actions:
                    successor = state.generateSuccessor(agentIndex, action)

                    if nextAgent == numAgents:
                        score = expectiMax(successor, depth - 1, 0)
                    else:
                        score = expectiMax(successor, depth, nextAgent)

                    total += probability * score

                return total
            
        # ROOT
        bestScore = float('-inf')
        bestAction = None

        # reference depth as self.depth since outside of fxn scope
        for action in gameState.getLegalActions(0):
            successor = gameState.generateSuccessor(0, action)
            value = expectiMax(successor, self.depth, 1)

            if value > bestScore:
                bestScore = value
                bestAction = action

        return bestAction

        util.raiseNotDefined()

def betterEvaluationFunction(currentGameState: GameState):
    """
    Your extreme ghost-hunting, pellet-nabbing, food-gobbling, unstoppable
    evaluation function (question 5).

    DESCRIPTION: <write something here so we know what you did>
    """
    "*** YOUR CODE HERE ***"
    if currentGameState.isWin():
        return float('inf')
    
    if currentGameState.isLose():
        return float('-inf')
    
    pos = currentGameState.getPacmanPosition()
    # return as list (coordinates)
    foodList = currentGameState.getFood().asList()
    ghostStates = currentGameState.getGhostStates()
    capsules = currentGameState.getCapsules()

    score = currentGameState.getScore()

    # FOOD
    if foodList:
        foodDistances = [manhattanDistance(pos, food) for food in foodList]
        closestFood = min(foodDistances)

        # move toward food
        score += 15.0 / (closestFood + 1)
        # strong pressure to reduce food count
        score -= 6 * len(foodList)

    score -= 25 * len(capsules)

    # ghosts
    for ghost in ghostStates:
        ghostPos = ghost.getPosition()
        dist = manhattanDistance(pos, ghostPos)

        # chase chosts after powerup
        if ghost.scaredTimer > 0:
            score += 200.0 / (dist + 1)

        else:
            if dist <= 1:
                return float('-inf')
            score -= 12.0 / (dist + 1)
    
    return score
    util.raiseNotDefined()

# Abbreviation
better = betterEvaluationFunction
