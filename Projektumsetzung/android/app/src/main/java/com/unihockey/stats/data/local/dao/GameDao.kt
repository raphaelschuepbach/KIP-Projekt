package com.unihockey.stats.data.local.dao

import androidx.room.*
import com.unihockey.stats.data.local.entities.GameEntity
import kotlinx.coroutines.flow.Flow

@Dao
interface GameDao {
    @Insert
    suspend fun insertGame(game: GameEntity): Long
    
    @Query("SELECT * FROM games WHERE id = :gameId")
    fun getGame(gameId: Int): Flow<GameEntity?>
    
    @Query("SELECT * FROM games ORDER BY gameDate DESC")
    fun getAllGames(): Flow<List<GameEntity>>
    
    @Query("SELECT * FROM games WHERE status = :status ORDER BY gameDate DESC")
    fun getGamesByStatus(status: String): Flow<List<GameEntity>>
    
    @Update
    suspend fun updateGame(game: GameEntity)
    
    @Query("UPDATE games SET status = :status WHERE id = :gameId")
    suspend fun updateGameStatus(gameId: Int, status: String)
    
    @Query("UPDATE games SET finishedAt = :finishedAt WHERE id = :gameId")
    suspend fun updateGameFinishedAt(gameId: Int, finishedAt: Long?)
}
