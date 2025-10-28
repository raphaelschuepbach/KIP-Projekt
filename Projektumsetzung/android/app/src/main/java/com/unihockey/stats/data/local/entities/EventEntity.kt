package com.unihockey.stats.data.local.entities

import androidx.room.Entity
import androidx.room.ForeignKey
import androidx.room.PrimaryKey

@Entity(
    tableName = "events",
    foreignKeys = [
        ForeignKey(
            entity = GameEntity::class,
            parentColumns = ["id"],
            childColumns = ["gameId"],
            onDelete = ForeignKey.CASCADE
        )
    ]
)
data class EventEntity(
    @PrimaryKey(autoGenerate = true) val id: Int = 0,
    val gameId: Int,
    val playerId: Int?,
    val lineNumber: Int?,
    val eventType: String,
    val gameTime: Int, // Sekunden
    val timestamp: Long,
    val isDeleted: Boolean = false,
    val syncedToServer: Boolean = false,
    val serverId: Int? = null
)
