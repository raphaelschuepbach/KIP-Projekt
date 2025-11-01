using UnihockeyStats.Domain.Enums;

namespace UnihockeyStats.Domain.Entities;

public class Game
{
    public int Id { get; set; }
    public DateTime Date { get; set; }
    public string Opponent { get; set; } = string.Empty;
    public bool Home { get; set; } = true;
    public GameStatus Status { get; set; } = GameStatus.Setup;
    public Period CurrentPeriod { get; set; } = Period.First;
    public DateTime? StartTimeUtc { get; set; }
    public DateTime? EndTimeUtc { get; set; }
    public DateTime CreatedAtUtc { get; set; } = DateTime.UtcNow;
    public DateTime UpdatedAtUtc { get; set; } = DateTime.UtcNow;
    public bool IsDeleted { get; set; } = false;

    // Period timing (server-authoritative)
    public DateTime? Period1StartUtc { get; set; }
    public DateTime? Period1EndUtc { get; set; }
    public DateTime? Period2StartUtc { get; set; }
    public DateTime? Period2EndUtc { get; set; }
    public DateTime? Period3StartUtc { get; set; }
    public DateTime? Period3EndUtc { get; set; }
    public DateTime? OvertimeStartUtc { get; set; }
    public DateTime? OvertimeEndUtc { get; set; }

    // Navigation properties
    public ICollection<GamePlayer> GamePlayers { get; set; } = new List<GamePlayer>();
    public ICollection<Event> Events { get; set; } = new List<Event>();

    // Computed properties
    public TimeSpan? CurrentGameTime
    {
        get
        {
            if (Status != GameStatus.Running || !StartTimeUtc.HasValue)
                return null;

            var now = DateTime.UtcNow;
            var totalTime = TimeSpan.Zero;

            // Add completed periods
            if (Period1StartUtc.HasValue && Period1EndUtc.HasValue)
                totalTime += Period1EndUtc.Value - Period1StartUtc.Value;
            if (Period2StartUtc.HasValue && Period2EndUtc.HasValue)
                totalTime += Period2EndUtc.Value - Period2StartUtc.Value;
            if (Period3StartUtc.HasValue && Period3EndUtc.HasValue)
                totalTime += Period3EndUtc.Value - Period3StartUtc.Value;
            if (OvertimeStartUtc.HasValue && OvertimeEndUtc.HasValue)
                totalTime += OvertimeEndUtc.Value - OvertimeStartUtc.Value;

            // Add current period time
            switch (CurrentPeriod)
            {
                case Period.First:
                    if (Period1StartUtc.HasValue)
                        totalTime += now - Period1StartUtc.Value;
                    break;
                case Period.Second:
                    if (Period2StartUtc.HasValue)
                        totalTime += now - Period2StartUtc.Value;
                    break;
                case Period.Third:
                    if (Period3StartUtc.HasValue)
                        totalTime += now - Period3StartUtc.Value;
                    break;
                case Period.Overtime:
                    if (OvertimeStartUtc.HasValue)
                        totalTime += now - OvertimeStartUtc.Value;
                    break;
            }

            return totalTime;
        }
    }

    public bool IsLive => Status == GameStatus.Running;
}

