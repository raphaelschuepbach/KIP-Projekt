using UnihockeyStats.Domain.Enums;

namespace UnihockeyStats.Domain.Entities;

public class Event
{
    public int Id { get; set; }
    public int GameId { get; set; }
    public int? PlayerId { get; set; }
    public int? LineNumber { get; set; }
    public EventType Type { get; set; }
    public Period Period { get; set; }
    public int GameTimeSeconds { get; set; } // Seconds since game start
    public DateTime TimestampUtc { get; set; } = DateTime.UtcNow;
    public string MetaJson { get; set; } = "{}"; // Additional metadata as JSON
    public DateTime UpdatedAtUtc { get; set; } = DateTime.UtcNow;
    public bool IsDeleted { get; set; } = false;

    // Navigation properties
    public Game Game { get; set; } = null!;
    public Player? Player { get; set; }

    // Computed properties
    public string DisplayTime
    {
        get
        {
            var minutes = GameTimeSeconds / 60;
            var seconds = GameTimeSeconds % 60;
            return $"{minutes:D2}:{seconds:D2}";
        }
    }
}

