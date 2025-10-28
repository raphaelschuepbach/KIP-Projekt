package com.unihockey.stats.data.local.entities

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "players")
data class PlayerEntity(
    @PrimaryKey val id: Int,
    val name: String,
    val role: String, // "goalkeeper" oder "field_player"
    val createdAt: Long
)
