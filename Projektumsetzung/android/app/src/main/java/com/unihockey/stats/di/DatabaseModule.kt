package com.unihockey.stats.di

import android.content.Context
import androidx.room.Room
import com.unihockey.stats.data.local.UnihockeyDatabase
import com.unihockey.stats.data.local.dao.*
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object DatabaseModule {
    
    @Provides
    @Singleton
    fun provideDatabase(@ApplicationContext context: Context): UnihockeyDatabase {
        return Room.databaseBuilder(
            context,
            UnihockeyDatabase::class.java,
            "unihockey_stats_db"
        ).build()
    }
    
    @Provides
    fun providePlayerDao(db: UnihockeyDatabase): PlayerDao = db.playerDao()
    
    @Provides
    fun provideGameDao(db: UnihockeyDatabase): GameDao = db.gameDao()
    
    @Provides
    fun provideGamePlayerDao(db: UnihockeyDatabase): GamePlayerDao = db.gamePlayerDao()
    
    @Provides
    fun provideEventDao(db: UnihockeyDatabase): EventDao = db.eventDao()
}
