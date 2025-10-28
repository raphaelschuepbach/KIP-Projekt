package com.unihockey.stats.navigation

import androidx.compose.runtime.Composable
import androidx.navigation.NavHostController
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import androidx.navigation.NavType
import com.unihockey.stats.ui.screens.GamePlayScreen
import com.unihockey.stats.ui.screens.GameSetupScreen

sealed class Screen(val route: String) {
    object GameSetup : Screen("game_setup")
    object GamePlay : Screen("game_play/{gameId}") {
        fun createRoute(gameId: Int) = "game_play/$gameId"
    }
}

@Composable
fun NavigationHost(navController: NavHostController = rememberNavController()) {
    NavHost(navController, startDestination = Screen.GameSetup.route) {
        composable(Screen.GameSetup.route) {
            GameSetupScreen(onGameStarted = { gameId ->
                navController.navigate(Screen.GamePlay.createRoute(gameId))
            })
        }
        composable(
            route = Screen.GamePlay.route,
            arguments = listOf(navArgument("gameId") { type = NavType.IntType })
        ) { backStackEntry ->
            val gameId = backStackEntry.arguments?.getInt("gameId") ?: 0
            GamePlayScreen(gameId = gameId)
        }
    }
}
