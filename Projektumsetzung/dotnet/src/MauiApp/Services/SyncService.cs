using System.Text.Json;
using UnihockeyStats.Core.Application.DTOs;

namespace UnihockeyStats.MauiApp.Services;

public class SyncService
{
    private readonly ApiClient _apiClient;
    private readonly LocalDbService _localDbService;
    private readonly Timer _syncTimer;
    private bool _isOnline = true;
    private DateTime _lastSync = DateTime.MinValue;

    public event EventHandler<bool>? OnlineStatusChanged;
    public event EventHandler<string>? SyncStatusChanged;

    public bool IsOnline
    {
        get => _isOnline;
        private set
        {
            if (_isOnline != value)
            {
                _isOnline = value;
                OnlineStatusChanged?.Invoke(this, value);
            }
        }
    }

    public SyncService(ApiClient apiClient, LocalDbService localDbService)
    {
        _apiClient = apiClient;
        _localDbService = localDbService;
        
        // Start sync timer every 2 seconds
        _syncTimer = new Timer(async _ => await PerformSync(), null, TimeSpan.Zero, TimeSpan.FromSeconds(2));
    }

    private async Task PerformSync()
    {
        try
        {
            // Check online status
            await CheckOnlineStatus();

            if (!IsOnline)
            {
                SyncStatusChanged?.Invoke(this, "Offline - Daten werden lokal gespeichert");
                return;
            }

            SyncStatusChanged?.Invoke(this, "Synchronisiere...");

            // Push local changes
            await PushLocalChanges();

            // Pull server changes
            await PullServerChanges();

            SyncStatusChanged?.Invoke(this, "Synchronisiert");
        }
        catch (Exception ex)
        {
            SyncStatusChanged?.Invoke(this, $"Sync-Fehler: {ex.Message}");
            IsOnline = false;
        }
    }

    private async Task CheckOnlineStatus()
    {
        try
        {
            // Try to get live game as a connectivity test
            await _apiClient.GetLiveGameAsync();
            IsOnline = true;
        }
        catch
        {
            IsOnline = false;
        }
    }

    private async Task PushLocalChanges()
    {
        var pendingItems = await _localDbService.GetPendingOutboxItemsAsync();

        foreach (var item in pendingItems)
        {
            try
            {
                var success = await ProcessOutboxItem(item);
                if (success)
                {
                    await _localDbService.MarkOutboxItemAsProcessedAsync(item.Id);
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Error processing outbox item {item.Id}: {ex.Message}");
            }
        }
    }

    private async Task<bool> ProcessOutboxItem(OutboxItem item)
    {
        var data = JsonSerializer.Deserialize<object>(item.Data);

        return item.Operation switch
        {
            "CreatePlayer" => await ProcessCreatePlayer(item, data),
            "UpdatePlayer" => await ProcessUpdatePlayer(item, data),
            "CreateGame" => await ProcessCreateGame(item, data),
            "CreateEvent" => await ProcessCreateEvent(item, data),
            "DeleteEvent" => await ProcessDeleteEvent(item, data),
            _ => false
        };
    }

    private async Task<bool> ProcessCreatePlayer(OutboxItem item, object? data)
    {
        if (data is not JsonElement jsonElement)
            return false;

        var dto = JsonSerializer.Deserialize<CreatePlayerDto>(jsonElement.GetRawText());
        if (dto == null)
            return false;

        var result = await _apiClient.CreatePlayerAsync(dto);
        return result != null;
    }

    private async Task<bool> ProcessCreateGame(OutboxItem item, object? data)
    {
        if (data is not JsonElement jsonElement)
            return false;

        var dto = JsonSerializer.Deserialize<CreateGameDto>(jsonElement.GetRawText());
        if (dto == null)
            return false;

        var result = await _apiClient.CreateGameAsync(dto);
        return result != null;
    }

    private async Task<bool> ProcessCreateEvent(OutboxItem item, object? data)
    {
        if (data is not JsonElement jsonElement)
            return false;

        var dto = JsonSerializer.Deserialize<CreateEventDto>(jsonElement.GetRawText());
        if (dto == null)
            return false;

        var result = await _apiClient.CreateEventAsync(dto);
        return result != null;
    }

    private async Task<bool> ProcessDeleteEvent(OutboxItem item, object? data)
    {
        if (data is not JsonElement jsonElement)
            return false;

        var eventId = jsonElement.GetInt32();
        return await _apiClient.DeleteEventAsync(eventId);
    }

    private async Task<bool> ProcessUpdatePlayer(OutboxItem item, object? data)
    {
        // TODO: Implement update player API call
        return false;
    }

    private async Task PullServerChanges()
    {
        // Pull players
        var updatedPlayers = await _apiClient.GetUpdatedPlayersSinceAsync(_lastSync);
        foreach (var player in updatedPlayers)
        {
            // TODO: Update local player with server data (LWW)
            await UpdateLocalPlayer(player);
        }

        // Pull games
        var updatedGames = await _apiClient.GetUpdatedGamesSinceAsync(_lastSync);
        foreach (var game in updatedGames)
        {
            // TODO: Update local game with server data (LWW)
            await UpdateLocalGame(game);
        }

        // Pull events
        var updatedEvents = await _apiClient.GetUpdatedEventsSinceAsync(_lastSync);
        foreach (var eventDto in updatedEvents)
        {
            // TODO: Update local event with server data (LWW)
            await UpdateLocalEvent(eventDto);
        }

        _lastSync = DateTime.UtcNow;
    }

    private async Task UpdateLocalPlayer(PlayerDto serverPlayer)
    {
        var localPlayer = await _localDbService.GetPlayerAsync(serverPlayer.Id);
        if (localPlayer == null)
        {
            // Create new player
            var createDto = new CreatePlayerDto
            {
                FirstName = serverPlayer.FirstName,
                LastName = serverPlayer.LastName,
                Number = serverPlayer.Number,
                Position = serverPlayer.Position
            };
            await _localDbService.CreatePlayerAsync(createDto);
        }
        else
        {
            // Update existing player (LWW)
            if (serverPlayer.UpdatedAtUtc > localPlayer.UpdatedAtUtc)
            {
                await _localDbService.UpdatePlayerAsync(serverPlayer);
            }
        }
    }

    private async Task UpdateLocalGame(GameDto serverGame)
    {
        var localGame = await _localDbService.GetGameAsync(serverGame.Id);
        if (localGame == null)
        {
            // Create new game
            var createDto = new CreateGameDto
            {
                Date = serverGame.Date,
                Opponent = serverGame.Opponent,
                Home = serverGame.Home,
                PlayerIds = serverGame.GamePlayers.Select(gp => gp.PlayerId).ToList()
            };
            await _localDbService.CreateGameAsync(createDto);
        }
        else
        {
            // Update existing game (LWW)
            if (serverGame.UpdatedAtUtc > localGame.UpdatedAtUtc)
            {
                // TODO: Implement game update
            }
        }
    }

    private async Task UpdateLocalEvent(EventDto serverEvent)
    {
        // TODO: Implement event update with LWW logic
    }

    public async Task AddPlayerToOutboxAsync(CreatePlayerDto dto)
    {
        await _localDbService.AddOutboxItemAsync("Player", 0, "CreatePlayer", dto);
    }

    public async Task AddGameToOutboxAsync(CreateGameDto dto)
    {
        await _localDbService.AddOutboxItemAsync("Game", 0, "CreateGame", dto);
    }

    public async Task AddEventToOutboxAsync(CreateEventDto dto)
    {
        await _localDbService.AddOutboxItemAsync("Event", 0, "CreateEvent", dto);
    }

    public async Task AddEventDeletionToOutboxAsync(int eventId)
    {
        await _localDbService.AddOutboxItemAsync("Event", eventId, "DeleteEvent", eventId);
    }

    public void Dispose()
    {
        _syncTimer?.Dispose();
    }
}
