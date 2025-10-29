using Microsoft.EntityFrameworkCore;
using UnihockeyStats.Core.Application.DTOs;
using UnihockeyStats.Domain.Entities;
using UnihockeyStats.Domain.Enums;

namespace UnihockeyStats.MauiApp.Services;

public class LocalDbService
{
    private readonly LocalDbContext _context;

    public LocalDbService()
    {
        _context = new LocalDbContext();
        _context.Database.EnsureCreated();
    }

    // Players
    public async Task<IEnumerable<PlayerDto>> GetPlayersAsync()
    {
        var players = await _context.Players
            .Where(p => !p.IsDeleted)
            .OrderBy(p => p.Number)
            .ToListAsync();
        
        return players.Select(MapToDto);
    }

    public async Task<PlayerDto?> GetPlayerAsync(int id)
    {
        var player = await _context.Players
            .FirstOrDefaultAsync(p => p.Id == id && !p.IsDeleted);
        
        return player != null ? MapToDto(player) : null;
    }

    public async Task<PlayerDto> CreatePlayerAsync(CreatePlayerDto dto)
    {
        var player = new Player
        {
            FirstName = dto.FirstName,
            LastName = dto.LastName,
            Number = dto.Number,
            Position = dto.Position,
            CreatedAtUtc = DateTime.UtcNow,
            UpdatedAtUtc = DateTime.UtcNow,
            SyncStatus = SyncStatus.Pending
        };

        _context.Players.Add(player);
        await _context.SaveChangesAsync();
        return MapToDto(player);
    }

    public async Task<PlayerDto> UpdatePlayerAsync(PlayerDto dto)
    {
        var player = await _context.Players.FindAsync(dto.Id);
        if (player == null)
            throw new ArgumentException($"Player with ID {dto.Id} not found");

        player.FirstName = dto.FirstName;
        player.LastName = dto.LastName;
        player.Number = dto.Number;
        player.Position = dto.Position;
        player.UpdatedAtUtc = DateTime.UtcNow;
        player.SyncStatus = SyncStatus.Pending;

        await _context.SaveChangesAsync();
        return MapToDto(player);
    }

    // Games
    public async Task<IEnumerable<GameDto>> GetGamesAsync()
    {
        var games = await _context.Games
            .Where(g => !g.IsDeleted)
            .Include(g => g.GamePlayers.Where(gp => !gp.IsDeleted))
                .ThenInclude(gp => gp.Player)
            .Include(g => g.Events.Where(e => !e.IsDeleted))
            .OrderByDescending(g => g.Date)
            .ToListAsync();

        return games.Select(MapToDto);
    }

    public async Task<GameDto?> GetGameAsync(int id)
    {
        var game = await _context.Games
            .Where(g => g.Id == id && !g.IsDeleted)
            .Include(g => g.GamePlayers.Where(gp => !gp.IsDeleted))
                .ThenInclude(gp => gp.Player)
            .Include(g => g.Events.Where(e => !e.IsDeleted))
            .FirstOrDefaultAsync();

        return game != null ? MapToDto(game) : null;
    }

    public async Task<GameDto?> GetLiveGameAsync()
    {
        var game = await _context.Games
            .Where(g => g.Status == GameStatus.Running && !g.IsDeleted)
            .Include(g => g.GamePlayers.Where(gp => !gp.IsDeleted))
                .ThenInclude(gp => gp.Player)
            .Include(g => g.Events.Where(e => !e.IsDeleted))
            .FirstOrDefaultAsync();

        return game != null ? MapToDto(game) : null;
    }

    public async Task<GameDto> CreateGameAsync(CreateGameDto dto)
    {
        var game = new Game
        {
            Date = dto.Date,
            Opponent = dto.Opponent,
            Home = dto.Home,
            Status = GameStatus.Setup,
            CreatedAtUtc = DateTime.UtcNow,
            UpdatedAtUtc = DateTime.UtcNow,
            SyncStatus = SyncStatus.Pending
        };

        _context.Games.Add(game);
        await _context.SaveChangesAsync();

        // Create game players
        foreach (var playerId in dto.PlayerIds)
        {
            var gamePlayer = new GamePlayer
            {
                GameId = game.Id,
                PlayerId = playerId,
                IsStarting = true,
                IsActive = true,
                UpdatedAtUtc = DateTime.UtcNow,
                SyncStatus = SyncStatus.Pending
            };
            _context.GamePlayers.Add(gamePlayer);
        }

        await _context.SaveChangesAsync();
        return MapToDto(game);
    }

    // Events
    public async Task<IEnumerable<EventDto>> GetEventsByGameIdAsync(int gameId)
    {
        var events = await _context.Events
            .Where(e => e.GameId == gameId && !e.IsDeleted)
            .Include(e => e.Player)
            .OrderBy(e => e.GameTimeSeconds)
            .ToListAsync();

        return events.Select(MapToDto);
    }

    public async Task<EventDto> CreateEventAsync(CreateEventDto dto)
    {
        var eventEntity = new Event
        {
            GameId = dto.GameId,
            PlayerId = dto.PlayerId,
            LineNumber = dto.LineNumber,
            Type = dto.Type,
            Period = dto.Period,
            GameTimeSeconds = dto.GameTimeSeconds,
            MetaJson = dto.MetaJson,
            TimestampUtc = DateTime.UtcNow,
            UpdatedAtUtc = DateTime.UtcNow,
            SyncStatus = SyncStatus.Pending
        };

        _context.Events.Add(eventEntity);
        await _context.SaveChangesAsync();
        return MapToDto(eventEntity);
    }

    public async Task<bool> DeleteEventAsync(int eventId)
    {
        var eventEntity = await _context.Events.FindAsync(eventId);
        if (eventEntity == null)
            return false;

        eventEntity.IsDeleted = true;
        eventEntity.UpdatedAtUtc = DateTime.UtcNow;
        eventEntity.SyncStatus = SyncStatus.Pending;
        await _context.SaveChangesAsync();
        return true;
    }

    // Sync methods
    public async Task<IEnumerable<PlayerDto>> GetUpdatedPlayersSinceAsync(DateTime since)
    {
        var players = await _context.Players
            .Where(p => p.UpdatedAtUtc > since)
            .OrderBy(p => p.UpdatedAtUtc)
            .ToListAsync();

        return players.Select(MapToDto);
    }

    public async Task<IEnumerable<GameDto>> GetUpdatedGamesSinceAsync(DateTime since)
    {
        var games = await _context.Games
            .Where(g => g.UpdatedAtUtc > since)
            .Include(g => g.GamePlayers.Where(gp => !gp.IsDeleted))
                .ThenInclude(gp => gp.Player)
            .Include(g => g.Events.Where(e => !e.IsDeleted))
            .OrderBy(g => g.UpdatedAtUtc)
            .ToListAsync();

        return games.Select(MapToDto);
    }

    public async Task<IEnumerable<EventDto>> GetUpdatedEventsSinceAsync(DateTime since)
    {
        var events = await _context.Events
            .Where(e => e.UpdatedAtUtc > since)
            .Include(e => e.Player)
            .OrderBy(e => e.UpdatedAtUtc)
            .ToListAsync();

        return events.Select(MapToDto);
    }

    // Outbox methods
    public async Task<IEnumerable<OutboxItem>> GetPendingOutboxItemsAsync()
    {
        return await _context.OutboxItems
            .Where(o => o.Status == OutboxStatus.Pending)
            .OrderBy(o => o.CreatedAtUtc)
            .ToListAsync();
    }

    public async Task AddOutboxItemAsync(string entityType, int entityId, string operation, object data)
    {
        var outboxItem = new OutboxItem
        {
            EntityType = entityType,
            EntityId = entityId,
            Operation = operation,
            Data = JsonSerializer.Serialize(data),
            CreatedAtUtc = DateTime.UtcNow,
            Status = OutboxStatus.Pending
        };

        _context.OutboxItems.Add(outboxItem);
        await _context.SaveChangesAsync();
    }

    public async Task MarkOutboxItemAsProcessedAsync(int outboxItemId)
    {
        var item = await _context.OutboxItems.FindAsync(outboxItemId);
        if (item != null)
        {
            item.Status = OutboxStatus.Processed;
            item.ProcessedAtUtc = DateTime.UtcNow;
            await _context.SaveChangesAsync();
        }
    }

    // Mapping methods
    private PlayerDto MapToDto(Player player)
    {
        return new PlayerDto
        {
            Id = player.Id,
            FirstName = player.FirstName,
            LastName = player.LastName,
            Number = player.Number,
            Position = player.Position,
            CreatedAtUtc = player.CreatedAtUtc,
            UpdatedAtUtc = player.UpdatedAtUtc,
            IsDeleted = player.IsDeleted,
            FullName = player.FullName,
            DisplayName = player.DisplayName
        };
    }

    private GameDto MapToDto(Game game)
    {
        return new GameDto
        {
            Id = game.Id,
            Date = game.Date,
            Opponent = game.Opponent,
            Home = game.Home,
            Status = game.Status,
            CurrentPeriod = game.CurrentPeriod,
            StartTimeUtc = game.StartTimeUtc,
            EndTimeUtc = game.EndTimeUtc,
            CreatedAtUtc = game.CreatedAtUtc,
            UpdatedAtUtc = game.UpdatedAtUtc,
            IsDeleted = game.IsDeleted,
            CurrentGameTime = game.CurrentGameTime,
            IsLive = game.IsLive,
            GamePlayers = game.GamePlayers.Select(MapToDto).ToList(),
            Events = game.Events.Select(MapToDto).ToList()
        };
    }

    private GamePlayerDto MapToDto(GamePlayer gamePlayer)
    {
        return new GamePlayerDto
        {
            Id = gamePlayer.Id,
            GameId = gamePlayer.GameId,
            PlayerId = gamePlayer.PlayerId,
            LineNumber = gamePlayer.LineNumber,
            IsStarting = gamePlayer.IsStarting,
            IsActive = gamePlayer.IsActive,
            UpdatedAtUtc = gamePlayer.UpdatedAtUtc,
            IsDeleted = gamePlayer.IsDeleted,
            Player = MapToDto(gamePlayer.Player),
            LineDisplay = gamePlayer.LineDisplay
        };
    }

    private EventDto MapToDto(Event eventEntity)
    {
        return new EventDto
        {
            Id = eventEntity.Id,
            GameId = eventEntity.GameId,
            PlayerId = eventEntity.PlayerId,
            LineNumber = eventEntity.LineNumber,
            Type = eventEntity.Type,
            Period = eventEntity.Period,
            GameTimeSeconds = eventEntity.GameTimeSeconds,
            TimestampUtc = eventEntity.TimestampUtc,
            MetaJson = eventEntity.MetaJson,
            UpdatedAtUtc = eventEntity.UpdatedAtUtc,
            IsDeleted = eventEntity.IsDeleted,
            Player = eventEntity.Player != null ? MapToDto(eventEntity.Player) : null,
            DisplayTime = eventEntity.DisplayTime
        };
    }
}

// Local entities with sync fields
public class LocalPlayer : Player
{
    public SyncStatus SyncStatus { get; set; } = SyncStatus.Synced;
    public DateTime? ClientUpdatedAtUtc { get; set; }
}

public class LocalGame : Game
{
    public SyncStatus SyncStatus { get; set; } = SyncStatus.Synced;
    public DateTime? ClientUpdatedAtUtc { get; set; }
}

public class LocalEvent : Event
{
    public SyncStatus SyncStatus { get; set; } = SyncStatus.Synced;
    public DateTime? ClientUpdatedAtUtc { get; set; }
}

public class LocalGamePlayer : GamePlayer
{
    public SyncStatus SyncStatus { get; set; } = SyncStatus.Synced;
    public DateTime? ClientUpdatedAtUtc { get; set; }
}

public class OutboxItem
{
    public int Id { get; set; }
    public string EntityType { get; set; } = string.Empty;
    public int EntityId { get; set; }
    public string Operation { get; set; } = string.Empty;
    public string Data { get; set; } = string.Empty;
    public DateTime CreatedAtUtc { get; set; }
    public DateTime? ProcessedAtUtc { get; set; }
    public OutboxStatus Status { get; set; } = OutboxStatus.Pending;
}

public enum SyncStatus
{
    Synced,
    Pending,
    Conflict
}

public enum OutboxStatus
{
    Pending,
    Processed,
    Failed
}
