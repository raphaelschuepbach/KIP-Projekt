package com.unihockey.stats.domain.repository

import com.unihockey.stats.domain.model.GameTimer
import kotlinx.coroutines.flow.Flow

interface TimerRepository {
    fun getTimer(): Flow<GameTimer>
    suspend fun startTimer()
    suspend fun pauseTimer()
    suspend fun resumeTimer()
    suspend fun stopTimer()
    suspend fun resetTimer()
    suspend fun updateTimer()
}
