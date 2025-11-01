using UnihockeyStats.Domain.Enums;

namespace UnihockeyStats.Core.Application.DTOs;

public class GameDto
{
    public int Id { get; set; }
    public DateTime Date { get; set; }
    public string Opponent { get; set; } = string.Empty;
    public bool Home { get; set; }
    public GameStatus Status { get; set; }
    public Period CurrentPeriod { get; set; }
    public DateTime? StartTimeUtc { get; set; }
    public DateTime? EndTimeUtc { get; set; }
    public DateTime CreatedAtUtc { get; set; }
    public DateTime UpdatedAtUtc { get; set; }
    public bool IsDeleted { get; set; }
    public TimeSpan? CurrentGameTime { get; set; }
    public bool IsLive { get; set; }
    public List<GamePlayerDto> GamePlayers { get; set; } = new();
    public List<EventDto> Events { get; set; } = new();
}

public class CreateGameDto
{
    public DateTime Date { get; set; }
    public string Opponent { get; set; } = string.Empty;
    public bool Home { get; set; } = true;
    public List<int> PlayerIds { get; set; } = new();
}

public class GamePlayerDto
{
    public int Id { get; set; }
    public int GameId { get; set; }
    public int PlayerId { get; set; }
    public int? LineNumber { get; set; }
    public bool IsStarting { get; set; }
    public bool IsActive { get; set; }
    public DateTime UpdatedAtUtc { get; set; }
    public bool IsDeleted { get; set; }
    public PlayerDto Player { get; set; } = null!;
    public string LineDisplay { get; set; } = string.Empty;
}

public class GameTimerDto
{
    public int Id { get; set; }
    public int GameId { get; set; }
    public GameStatus Status { get; set; }
    public Period CurrentPeriod { get; set; }
    public DateTime? GameStartUtc { get; set; }
    public DateTime? GameEndUtc { get; set; }
    public DateTime UpdatedAtUtc { get; set; }
    public TimeSpan? CurrentGameTime { get; set; }
    public int CurrentGameTimeSeconds { get; set; }
}

