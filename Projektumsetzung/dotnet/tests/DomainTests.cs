using Xunit;
using UnihockeyStats.Domain.Entities;
using UnihockeyStats.Domain.Enums;

namespace UnihockeyStats.Tests.Domain;

public class PlayerTests
{
    [Fact]
    public void Player_FullName_ReturnsCorrectFormat()
    {
        // Arrange
        var player = new Player
        {
            FirstName = "Max",
            LastName = "Mustermann",
            Number = 10
        };

        // Act
        var fullName = player.FullName;
        var displayName = player.DisplayName;

        // Assert
        Assert.Equal("Max Mustermann", fullName);
        Assert.Equal("10 - Max Mustermann", displayName);
    }
}

public class GameTests
{
    [Fact]
    public void Game_IsLive_ReturnsTrueWhenRunning()
    {
        // Arrange
        var game = new Game
        {
            Status = GameStatus.Running
        };

        // Act
        var isLive = game.IsLive;

        // Assert
        Assert.True(isLive);
    }

    [Fact]
    public void Game_IsLive_ReturnsFalseWhenNotRunning()
    {
        // Arrange
        var game = new Game
        {
            Status = GameStatus.Setup
        };

        // Act
        var isLive = game.IsLive;

        // Assert
        Assert.False(isLive);
    }
}

public class EventTests
{
    [Fact]
    public void Event_DisplayTime_ReturnsCorrectFormat()
    {
        // Arrange
        var eventEntity = new Event
        {
            GameTimeSeconds = 125 // 2 minutes 5 seconds
        };

        // Act
        var displayTime = eventEntity.DisplayTime;

        // Assert
        Assert.Equal("02:05", displayTime);
    }
}
