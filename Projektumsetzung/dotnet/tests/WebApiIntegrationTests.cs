using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using System.Net.Http.Json;
using UnihockeyStats.Core.Application.DTOs;
using UnihockeyStats.Domain.Enums;
using UnihockeyStats.Infrastructure.Persistence;
using Xunit;

namespace UnihockeyStats.Tests.Integration;

public class WebApiTests : IClassFixture<WebApplicationFactory<Program>>, IDisposable
{
    private readonly WebApplicationFactory<Program> _factory;
    private readonly HttpClient _client;
    private readonly UnihockeyDbContext _context;

    public WebApiTests(WebApplicationFactory<Program> factory)
    {
        _factory = factory.WithWebHostBuilder(builder =>
        {
            builder.ConfigureServices(services =>
            {
                // Remove existing DbContext
                var descriptor = services.SingleOrDefault(
                    d => d.ServiceType == typeof(DbContextOptions<UnihockeyDbContext>));
                if (descriptor != null)
                {
                    services.Remove(descriptor);
                }

                // Add InMemory database
                services.AddDbContext<UnihockeyDbContext>(options =>
                {
                    options.UseInMemoryDatabase("TestDb");
                });
            });
        });

        _client = _factory.CreateClient();

        var scope = _factory.Services.CreateScope();
        _context = scope.ServiceProvider.GetRequiredService<UnihockeyDbContext>();
    }

    [Fact]
    public async Task GetPlayers_ReturnsEmptyList_WhenNoPlayersExist()
    {
        // Act
        var response = await _client.GetAsync("/api/v1/players");

        // Assert
        response.EnsureSuccessStatusCode();
        var players = await response.Content.ReadFromJsonAsync<IEnumerable<PlayerDto>>();
        Assert.NotNull(players);
        Assert.Empty(players);
    }

    [Fact]
    public async Task CreatePlayer_ReturnsCreatedPlayer()
    {
        // Arrange
        var createDto = new CreatePlayerDto
        {
            FirstName = "Test",
            LastName = "Player",
            Number = 1,
            Position = PlayerRole.FieldPlayer
        };

        // Act
        var response = await _client.PostAsJsonAsync("/api/v1/players", createDto);

        // Assert
        response.EnsureSuccessStatusCode();
        var player = await response.Content.ReadFromJsonAsync<PlayerDto>();
        Assert.NotNull(player);
        Assert.Equal("Test", player.FirstName);
        Assert.Equal("Player", player.LastName);
        Assert.Equal(1, player.Number);
    }

    [Fact]
    public async Task GetGames_ReturnsEmptyList_WhenNoGamesExist()
    {
        // Act
        var response = await _client.GetAsync("/api/v1/games");

        // Assert
        response.EnsureSuccessStatusCode();
        var games = await response.Content.ReadFromJsonAsync<IEnumerable<GameDto>>();
        Assert.NotNull(games);
        Assert.Empty(games);
    }

    [Fact]
    public async Task GetLiveGame_ReturnsNoContent_WhenNoLiveGameExists()
    {
        // Act
        var response = await _client.GetAsync("/api/v1/games/live");

        // Assert
        Assert.Equal(System.Net.HttpStatusCode.NoContent, response.StatusCode);
    }

    public void Dispose()
    {
        _context?.Database.EnsureDeleted();
        _context?.Dispose();
        _client?.Dispose();
    }
}
