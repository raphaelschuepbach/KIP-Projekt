package com.unihockey.stats.di

import com.unihockey.stats.data.repository.EventRepositoryImpl
import com.unihockey.stats.data.repository.GameRepositoryImpl
import com.unihockey.stats.data.repository.PlayerRepositoryImpl
import com.unihockey.stats.domain.repository.EventRepository
import com.unihockey.stats.domain.repository.GameRepository
import com.unihockey.stats.domain.repository.PlayerRepository
import dagger.Binds
import dagger.Module
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
abstract class RepositoryModule {

    @Binds
    @Singleton
    abstract fun bindPlayerRepository(
        playerRepositoryImpl: PlayerRepositoryImpl
    ): PlayerRepository

    @Binds
    @Singleton
    abstract fun bindGameRepository(
        gameRepositoryImpl: GameRepositoryImpl
    ): GameRepository

    @Binds
    @Singleton
    abstract fun bindEventRepository(
        eventRepositoryImpl: EventRepositoryImpl
    ): EventRepository
}
