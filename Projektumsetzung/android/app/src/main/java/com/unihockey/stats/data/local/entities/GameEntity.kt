package com.unihockey.stats.data.local.entities

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "games")
data class GameEntity(
    @PrimaryKey(autoGenerate = true) val id: Int = 0,
    val opponentName: String,
    val gameDate: Long,
    val status: String, // "setup", "running", "paused", "finished"
    val createdAt: Long,
    val finishedAt: Long?,
    val syncedToServer: Boolean = false,
    val serverId: Int? = null
)
