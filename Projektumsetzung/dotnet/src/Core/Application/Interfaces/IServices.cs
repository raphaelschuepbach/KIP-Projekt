using UnihockeyStats.Core.Application.DTOs;
using UnihockeyStats.Domain.Enums;

namespace UnihockeyStats.Core.Application.Interfaces;

public interface IPlayerService
{
    Task<IEnumerable<PlayerDto>> GetAllPlayersAsync(CancellationToken cancellationToken = default);
    Task<PlayerDto?> GetPlayerByIdAsync(int id, CancellationToken cancellationToken = default);
    Task<PlayerDto> CreatePlayerAsync(CreatePlayerDto dto, CancellationToken cancellationToken = default);
    Task<PlayerDto> UpdatePlayerAsync(int id, UpdatePlayerDto dto, CancellationToken cancellationToken = default);
    Task DeletePlayerAsync(int id, CancellationToken cancellationToken = default);
    Task<IEnumerable<PlayerDto>> GetUpdatedPlayersSinceAsync(DateTime since, CancellationToken cancellationToken = default);
}

public interface IGameService
{
    Task<IEnumerable<GameDto>> GetAllGamesAsync(CancellationToken cancellationToken = default);
    Task<GameDto?> GetGameByIdAsync(int id, CancellationToken cancellationToken = default);
    Task<GameDto?> GetLiveGameAsync(CancellationToken cancellationToken = default);
    Task<GameDto> CreateGameAsync(CreateGameDto dto, CancellationToken cancellationToken = default);
    Task<GameDto> StartGameAsync(int gameId, CancellationToken cancellationToken = default);
    Task<GameDto> StartPeriodAsync(int gameId, Period period, CancellationToken cancellationToken = default);
    Task<GameDto> StopPeriodAsync(int gameId, Period period, CancellationToken cancellationToken = default);
    Task<GameDto> EndGameAsync(int gameId, CancellationToken cancellationToken = default);
    Task DeleteGameAsync(int id, CancellationToken cancellationToken = default);
    Task<IEnumerable<GameDto>> GetUpdatedGamesSinceAsync(DateTime since, CancellationToken cancellationToken = default);
    Task<IEnumerable<GameDto>> GetFinishedGamesAsync(CancellationToken cancellationToken = default);
}

public interface IEventService
{
    Task<IEnumerable<EventDto>> GetEventsByGameIdAsync(int gameId, CancellationToken cancellationToken = default);
    Task<IEnumerable<EventDto>> GetEventsByGameIdSinceAsync(int gameId, DateTime since, CancellationToken cancellationToken = default);
    Task<EventDto?> GetEventByIdAsync(int id, CancellationToken cancellationToken = default);
    Task<EventDto> CreateEventAsync(CreateEventDto dto, CancellationToken cancellationToken = default);
    Task<EventDto> UpdateEventAsync(int id, UpdateEventDto dto, CancellationToken cancellationToken = default);
    Task DeleteEventAsync(int id, CancellationToken cancellationToken = default);
    Task<IEnumerable<EventDto>> GetUpdatedEventsSinceAsync(DateTime since, CancellationToken cancellationToken = default);
}

public interface IStatisticsService
{
    Task<StatisticsDto> GetStatisticsAsync(int? gameId = null, CancellationToken cancellationToken = default);
}

public class StatisticsDto
{
    public int TotalGames { get; set; }
    public int Wins { get; set; }
    public int Losses { get; set; }
    public int Ties { get; set; }
    public int TotalGoals { get; set; }
    public int TotalAssists { get; set; }
    public int TotalPenalties { get; set; }
    public List<PlayerStatisticsDto> TopScorers { get; set; } = new();
    public List<PlayerStatisticsDto> TopAssists { get; set; } = new();
    public List<GameStatisticsDto> GameStats { get; set; } = new();
}

public class PlayerStatisticsDto
{
    public int PlayerId { get; set; }
    public string PlayerName { get; set; } = string.Empty;
    public int Goals { get; set; }
    public int Assists { get; set; }
    public int Points { get; set; }
    public int Penalties { get; set; }
}

public class GameStatisticsDto
{
    public int GameId { get; set; }
    public DateTime Date { get; set; }
    public string Opponent { get; set; } = string.Empty;
    public int Goals { get; set; }
    public int Assists { get; set; }
    public int Penalties { get; set; }
    public List<PeriodStatisticsDto> PeriodStats { get; set; } = new();
}

public class PeriodStatisticsDto
{
    public Period Period { get; set; }
    public int Goals { get; set; }
    public int Assists { get; set; }
    public int Penalties { get; set; }
}

