package com.unihockey.stats.data.local

import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase
import android.content.Context
import com.unihockey.stats.data.local.dao.*
import com.unihockey.stats.data.local.entities.*

@Database(
    entities = [
        PlayerEntity::class,
        GameEntity::class,
        GamePlayerEntity::class,
        EventEntity::class
    ],
    version = 1,
    exportSchema = false
)
abstract class UnihockeyDatabase : RoomDatabase() {
    abstract fun playerDao(): PlayerDao
    abstract fun gameDao(): GameDao
    abstract fun gamePlayerDao(): GamePlayerDao
    abstract fun eventDao(): EventDao
}
