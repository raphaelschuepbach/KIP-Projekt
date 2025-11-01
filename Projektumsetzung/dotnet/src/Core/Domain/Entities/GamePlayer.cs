namespace UnihockeyStats.Domain.Entities;

public class GamePlayer
{
    public int Id { get; set; }
    public int GameId { get; set; }
    public int PlayerId { get; set; }
    public int? LineNumber { get; set; } // 1-3 for field players, null for goalkeeper
    public bool IsStarting { get; set; } = true;
    public bool IsActive { get; set; } = true;
    public DateTime UpdatedAtUtc { get; set; } = DateTime.UtcNow;
    public bool IsDeleted { get; set; } = false;

    // Navigation properties
    public Game Game { get; set; } = null!;
    public Player Player { get; set; } = null!;

    // Computed properties
    public string LineDisplay => LineNumber?.ToString() ?? "GK";
}

