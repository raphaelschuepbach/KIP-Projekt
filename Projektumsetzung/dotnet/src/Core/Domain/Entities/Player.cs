using UnihockeyStats.Domain.Enums;

namespace UnihockeyStats.Domain.Entities;

public class Player
{
    public int Id { get; set; }
    public string FirstName { get; set; } = string.Empty;
    public string LastName { get; set; } = string.Empty;
    public int Number { get; set; }
    public PlayerRole Position { get; set; }
    public DateTime CreatedAtUtc { get; set; } = DateTime.UtcNow;
    public DateTime UpdatedAtUtc { get; set; } = DateTime.UtcNow;
    public bool IsDeleted { get; set; } = false;

    // Navigation properties
    public ICollection<GamePlayer> GamePlayers { get; set; } = new List<GamePlayer>();
    public ICollection<Event> Events { get; set; } = new List<Event>();

    // Computed properties
    public string FullName => $"{FirstName} {LastName}";
    public string DisplayName => $"{Number} - {FullName}";
}

