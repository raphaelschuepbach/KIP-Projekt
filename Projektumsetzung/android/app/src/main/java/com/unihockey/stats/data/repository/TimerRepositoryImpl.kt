package com.unihockey.stats.data.repository

import com.unihockey.stats.domain.model.GamePhase
import com.unihockey.stats.domain.model.GameTimer
import com.unihockey.stats.domain.repository.TimerRepository
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class TimerRepositoryImpl @Inject constructor() : TimerRepository {
    
    private val _timer = MutableStateFlow(
        GameTimer(
            totalTime = 0,
            currentTime = 0,
            isRunning = false,
            isPaused = false,
            period = 1,
            periodTime = 0
        )
    )
    
    private var startTime: Long = 0
    private var pausedTime: Long = 0
    
    override fun getTimer(): Flow<GameTimer> = _timer.asStateFlow()
    
    override suspend fun startTimer() {
        val currentTimer = _timer.value
        if (!currentTimer.isRunning) {
            startTime = System.currentTimeMillis()
            _timer.value = currentTimer.copy(
                isRunning = true,
                isPaused = false
            )
        }
    }
    
    override suspend fun pauseTimer() {
        val currentTimer = _timer.value
        if (currentTimer.isRunning && !currentTimer.isPaused) {
            pausedTime = System.currentTimeMillis()
            _timer.value = currentTimer.copy(
                isPaused = true
            )
        }
    }
    
    override suspend fun resumeTimer() {
        val currentTimer = _timer.value
        if (currentTimer.isRunning && currentTimer.isPaused) {
            startTime += (System.currentTimeMillis() - pausedTime)
            _timer.value = currentTimer.copy(
                isPaused = false
            )
        }
    }
    
    override suspend fun stopTimer() {
        _timer.value = _timer.value.copy(
            isRunning = false,
            isPaused = false
        )
    }
    
    override suspend fun resetTimer() {
        startTime = 0
        pausedTime = 0
        _timer.value = GameTimer()
    }
    
    override suspend fun updateTimer() {
        val currentTimer = _timer.value
        if (currentTimer.isRunning && !currentTimer.isPaused) {
            val elapsed = (System.currentTimeMillis() - startTime) / 1000
            val newCurrentTime = elapsed.toInt()
            val newTotalTime = currentTimer.totalTime + (newCurrentTime - currentTimer.currentTime)
            
            // Berechne Periode basierend auf Gesamtzeit
            val newPeriod = when {
                newTotalTime < 600 -> 1 // 0-10 Minuten: 1. Drittel
                newTotalTime < 1200 -> 2 // 10-20 Minuten: 2. Drittel
                else -> 3 // 20+ Minuten: 3. Drittel
            }
            
            val newPeriodTime = when (newPeriod) {
                1 -> newTotalTime
                2 -> newTotalTime - 600
                3 -> newTotalTime - 1200
                else -> 0
            }
            
            _timer.value = currentTimer.copy(
                currentTime = newCurrentTime,
                totalTime = newTotalTime,
                period = newPeriod,
                periodTime = newPeriodTime
            )
        }
    }
}
