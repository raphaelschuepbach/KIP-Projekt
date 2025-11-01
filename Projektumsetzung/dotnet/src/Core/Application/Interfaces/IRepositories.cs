using UnihockeyStats.Domain.Entities;

namespace UnihockeyStats.Core.Application.Interfaces;

public interface IPlayerRepository
{
    Task<IEnumerable<Player>> GetAllAsync(CancellationToken cancellationToken = default);
    Task<Player?> GetByIdAsync(int id, CancellationToken cancellationToken = default);
    Task<Player> CreateAsync(Player player, CancellationToken cancellationToken = default);
    Task<Player> UpdateAsync(Player player, CancellationToken cancellationToken = default);
    Task DeleteAsync(int id, CancellationToken cancellationToken = default);
    Task<IEnumerable<Player>> GetUpdatedSinceAsync(DateTime since, CancellationToken cancellationToken = default);
}

public interface IGameRepository
{
    Task<IEnumerable<Game>> GetAllAsync(CancellationToken cancellationToken = default);
    Task<Game?> GetByIdAsync(int id, CancellationToken cancellationToken = default);
    Task<Game?> GetLiveGameAsync(CancellationToken cancellationToken = default);
    Task<Game> CreateAsync(Game game, CancellationToken cancellationToken = default);
    Task<Game> UpdateAsync(Game game, CancellationToken cancellationToken = default);
    Task DeleteAsync(int id, CancellationToken cancellationToken = default);
    Task<IEnumerable<Game>> GetUpdatedSinceAsync(DateTime since, CancellationToken cancellationToken = default);
    Task<IEnumerable<Game>> GetFinishedGamesAsync(CancellationToken cancellationToken = default);
}

public interface IEventRepository
{
    Task<IEnumerable<Event>> GetByGameIdAsync(int gameId, CancellationToken cancellationToken = default);
    Task<IEnumerable<Event>> GetByGameIdSinceAsync(int gameId, DateTime since, CancellationToken cancellationToken = default);
    Task<Event?> GetByIdAsync(int id, CancellationToken cancellationToken = default);
    Task<Event> CreateAsync(Event eventEntity, CancellationToken cancellationToken = default);
    Task<Event> UpdateAsync(Event eventEntity, CancellationToken cancellationToken = default);
    Task DeleteAsync(int id, CancellationToken cancellationToken = default);
    Task<IEnumerable<Event>> GetUpdatedSinceAsync(DateTime since, CancellationToken cancellationToken = default);
}

public interface IGamePlayerRepository
{
    Task<IEnumerable<GamePlayer>> GetByGameIdAsync(int gameId, CancellationToken cancellationToken = default);
    Task<GamePlayer> CreateAsync(GamePlayer gamePlayer, CancellationToken cancellationToken = default);
    Task<GamePlayer> UpdateAsync(GamePlayer gamePlayer, CancellationToken cancellationToken = default);
    Task DeleteAsync(int id, CancellationToken cancellationToken = default);
    Task<IEnumerable<GamePlayer>> GetUpdatedSinceAsync(DateTime since, CancellationToken cancellationToken = default);
}

public interface IGameTimerRepository
{
    Task<GameTimer?> GetByGameIdAsync(int gameId, CancellationToken cancellationToken = default);
    Task<GameTimer> CreateAsync(GameTimer gameTimer, CancellationToken cancellationToken = default);
    Task<GameTimer> UpdateAsync(GameTimer gameTimer, CancellationToken cancellationToken = default);
    Task DeleteAsync(int id, CancellationToken cancellationToken = default);
}

