using UnihockeyStats.Domain.Enums;

namespace UnihockeyStats.Core.Application.DTOs;

public class EventDto
{
    public int Id { get; set; }
    public int GameId { get; set; }
    public int? PlayerId { get; set; }
    public int? LineNumber { get; set; }
    public EventType Type { get; set; }
    public Period Period { get; set; }
    public int GameTimeSeconds { get; set; }
    public DateTime TimestampUtc { get; set; }
    public string MetaJson { get; set; } = string.Empty;
    public DateTime UpdatedAtUtc { get; set; }
    public bool IsDeleted { get; set; }
    public PlayerDto? Player { get; set; }
    public string DisplayTime { get; set; } = string.Empty;
}

public class CreateEventDto
{
    public int GameId { get; set; }
    public int? PlayerId { get; set; }
    public int? LineNumber { get; set; }
    public EventType Type { get; set; }
    public Period Period { get; set; }
    public int GameTimeSeconds { get; set; }
    public string MetaJson { get; set; } = "{}";
}

public class UpdateEventDto
{
    public int? PlayerId { get; set; }
    public int? LineNumber { get; set; }
    public EventType Type { get; set; }
    public Period Period { get; set; }
    public int GameTimeSeconds { get; set; }
    public string MetaJson { get; set; } = "{}";
}

