package com.unihockey.stats.data.repository

import com.unihockey.stats.data.local.dao.GameDao
import com.unihockey.stats.data.local.dao.GamePlayerDao
import com.unihockey.stats.data.local.dao.PlayerDao
import com.unihockey.stats.data.local.entities.GameEntity
import com.unihockey.stats.data.local.entities.GamePlayerEntity
import com.unihockey.stats.domain.model.Game
import com.unihockey.stats.domain.model.GameStatus
import com.unihockey.stats.domain.repository.GameRepository
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import javax.inject.Inject

class GameRepositoryImpl @Inject constructor(
    private val gameDao: GameDao,
    private val gamePlayerDao: GamePlayerDao,
    private val playerDao: PlayerDao
) : GameRepository {

    override suspend fun createGame(
        opponentName: String,
        gameDate: Long,
        playerAssignments: List<Pair<Int, Int?>>
    ): Int {
        val game = GameEntity(
            opponentName = opponentName,
            gameDate = gameDate,
            status = "setup",
            createdAt = System.currentTimeMillis(),
            finishedAt = null
        )
        val gameId = gameDao.insertGame(game).toInt()
        
        val gamePlayers = playerAssignments.map { (playerId, lineNumber) ->
            GamePlayerEntity(
                gameId = gameId,
                playerId = playerId,
                lineNumber = lineNumber,
                isActive = true
            )
        }
        gamePlayerDao.insertGamePlayers(gamePlayers)
        
        return gameId
    }

    override fun getGame(gameId: Int): Flow<Game?> {
        return gameDao.getGame(gameId).map { it?.toDomain() }
    }

    override fun getAllGames(): Flow<List<Game>> {
        return gameDao.getAllGames().map { entities ->
            entities.map { it.toDomain() }
        }
    }

    override suspend fun updateGameStatus(gameId: Int, status: GameStatus) {
        gameDao.updateGameStatus(gameId, status.name.lowercase())
    }
}

private fun GameEntity.toDomain(): Game {
    return Game(
        id = id,
        opponentName = opponentName,
        gameDate = gameDate,
        status = when (status) {
            "setup" -> GameStatus.SETUP
            "running" -> GameStatus.RUNNING
            "paused" -> GameStatus.PAUSED
            "finished" -> GameStatus.FINISHED
            else -> GameStatus.SETUP
        },
        createdAt = createdAt,
        finishedAt = finishedAt
    )
}
