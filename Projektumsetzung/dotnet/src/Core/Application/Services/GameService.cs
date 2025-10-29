using AutoMapper;
using UnihockeyStats.Core.Application.DTOs;
using UnihockeyStats.Core.Application.Interfaces;
using UnihockeyStats.Domain.Entities;
using UnihockeyStats.Domain.Enums;

namespace UnihockeyStats.Core.Application.Services;

public class GameService : IGameService
{
    private readonly IGameRepository _gameRepository;
    private readonly IGamePlayerRepository _gamePlayerRepository;
    private readonly IGameTimerRepository _gameTimerRepository;
    private readonly IMapper _mapper;

    public GameService(
        IGameRepository gameRepository,
        IGamePlayerRepository gamePlayerRepository,
        IGameTimerRepository gameTimerRepository,
        IMapper mapper)
    {
        _gameRepository = gameRepository;
        _gamePlayerRepository = gamePlayerRepository;
        _gameTimerRepository = gameTimerRepository;
        _mapper = mapper;
    }

    public async Task<IEnumerable<GameDto>> GetAllGamesAsync(CancellationToken cancellationToken = default)
    {
        var games = await _gameRepository.GetAllAsync(cancellationToken);
        return _mapper.Map<IEnumerable<GameDto>>(games);
    }

    public async Task<GameDto?> GetGameByIdAsync(int id, CancellationToken cancellationToken = default)
    {
        var game = await _gameRepository.GetByIdAsync(id, cancellationToken);
        return game != null ? _mapper.Map<GameDto>(game) : null;
    }

    public async Task<GameDto?> GetLiveGameAsync(CancellationToken cancellationToken = default)
    {
        var game = await _gameRepository.GetLiveGameAsync(cancellationToken);
        return game != null ? _mapper.Map<GameDto>(game) : null;
    }

    public async Task<GameDto> CreateGameAsync(CreateGameDto dto, CancellationToken cancellationToken = default)
    {
        var game = new Game
        {
            Date = dto.Date,
            Opponent = dto.Opponent,
            Home = dto.Home,
            Status = GameStatus.Setup
        };

        var createdGame = await _gameRepository.CreateAsync(game, cancellationToken);

        // Create game players
        foreach (var playerId in dto.PlayerIds)
        {
            var gamePlayer = new GamePlayer
            {
                GameId = createdGame.Id,
                PlayerId = playerId,
                IsStarting = true,
                IsActive = true
            };
            await _gamePlayerRepository.CreateAsync(gamePlayer, cancellationToken);
        }

        // Create game timer
        var gameTimer = new GameTimer
        {
            GameId = createdGame.Id,
            Status = GameStatus.Setup,
            CurrentPeriod = Period.First
        };
        await _gameTimerRepository.CreateAsync(gameTimer, cancellationToken);

        return _mapper.Map<GameDto>(createdGame);
    }

    public async Task<GameDto> StartGameAsync(int gameId, CancellationToken cancellationToken = default)
    {
        var game = await _gameRepository.GetByIdAsync(gameId, cancellationToken);
        if (game == null)
            throw new ArgumentException($"Game with ID {gameId} not found");

        var gameTimer = await _gameTimerRepository.GetByGameIdAsync(gameId, cancellationToken);
        if (gameTimer == null)
            throw new ArgumentException($"GameTimer for Game ID {gameId} not found");

        game.Status = GameStatus.Running;
        game.StartTimeUtc = DateTime.UtcNow;

        gameTimer.Status = GameStatus.Running;
        gameTimer.GameStartUtc = DateTime.UtcNow;
        gameTimer.Period1StartUtc = DateTime.UtcNow;

        await _gameRepository.UpdateAsync(game, cancellationToken);
        await _gameTimerRepository.UpdateAsync(gameTimer, cancellationToken);

        return _mapper.Map<GameDto>(game);
    }

    public async Task<GameDto> StartPeriodAsync(int gameId, Period period, CancellationToken cancellationToken = default)
    {
        var game = await _gameRepository.GetByIdAsync(gameId, cancellationToken);
        if (game == null)
            throw new ArgumentException($"Game with ID {gameId} not found");

        var gameTimer = await _gameTimerRepository.GetByGameIdAsync(gameId, cancellationToken);
        if (gameTimer == null)
            throw new ArgumentException($"GameTimer for Game ID {gameId} not found");

        game.CurrentPeriod = period;
        gameTimer.CurrentPeriod = period;

        // Set period start time
        var now = DateTime.UtcNow;
        switch (period)
        {
            case Period.First:
                gameTimer.Period1StartUtc = now;
                break;
            case Period.Second:
                gameTimer.Period2StartUtc = now;
                break;
            case Period.Third:
                gameTimer.Period3StartUtc = now;
                break;
            case Period.Overtime:
                gameTimer.OvertimeStartUtc = now;
                break;
        }

        await _gameRepository.UpdateAsync(game, cancellationToken);
        await _gameTimerRepository.UpdateAsync(gameTimer, cancellationToken);

        return _mapper.Map<GameDto>(game);
    }

    public async Task<GameDto> StopPeriodAsync(int gameId, Period period, CancellationToken cancellationToken = default)
    {
        var game = await _gameRepository.GetByIdAsync(gameId, cancellationToken);
        if (game == null)
            throw new ArgumentException($"Game with ID {gameId} not found");

        var gameTimer = await _gameTimerRepository.GetByGameIdAsync(gameId, cancellationToken);
        if (gameTimer == null)
            throw new ArgumentException($"GameTimer for Game ID {gameId} not found");

        // Set period end time
        var now = DateTime.UtcNow;
        switch (period)
        {
            case Period.First:
                gameTimer.Period1EndUtc = now;
                break;
            case Period.Second:
                gameTimer.Period2EndUtc = now;
                break;
            case Period.Third:
                gameTimer.Period3EndUtc = now;
                break;
            case Period.Overtime:
                gameTimer.OvertimeEndUtc = now;
                break;
        }

        await _gameRepository.UpdateAsync(game, cancellationToken);
        await _gameTimerRepository.UpdateAsync(gameTimer, cancellationToken);

        return _mapper.Map<GameDto>(game);
    }

    public async Task<GameDto> EndGameAsync(int gameId, CancellationToken cancellationToken = default)
    {
        var game = await _gameRepository.GetByIdAsync(gameId, cancellationToken);
        if (game == null)
            throw new ArgumentException($"Game with ID {gameId} not found");

        var gameTimer = await _gameTimerRepository.GetByGameIdAsync(gameId, cancellationToken);
        if (gameTimer == null)
            throw new ArgumentException($"GameTimer for Game ID {gameId} not found");

        game.Status = GameStatus.Finished;
        game.EndTimeUtc = DateTime.UtcNow;

        gameTimer.Status = GameStatus.Finished;
        gameTimer.GameEndUtc = DateTime.UtcNow;

        await _gameRepository.UpdateAsync(game, cancellationToken);
        await _gameTimerRepository.UpdateAsync(gameTimer, cancellationToken);

        return _mapper.Map<GameDto>(game);
    }

    public async Task DeleteGameAsync(int id, CancellationToken cancellationToken = default)
    {
        await _gameRepository.DeleteAsync(id, cancellationToken);
    }

    public async Task<IEnumerable<GameDto>> GetUpdatedGamesSinceAsync(DateTime since, CancellationToken cancellationToken = default)
    {
        var games = await _gameRepository.GetUpdatedSinceAsync(since, cancellationToken);
        return _mapper.Map<IEnumerable<GameDto>>(games);
    }

    public async Task<IEnumerable<GameDto>> GetFinishedGamesAsync(CancellationToken cancellationToken = default)
    {
        var games = await _gameRepository.GetFinishedGamesAsync(cancellationToken);
        return _mapper.Map<IEnumerable<GameDto>>(games);
    }
}
