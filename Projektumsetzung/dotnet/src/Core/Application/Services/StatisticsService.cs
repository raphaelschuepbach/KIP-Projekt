using AutoMapper;
using UnihockeyStats.Core.Application.DTOs;
using UnihockeyStats.Core.Application.Interfaces;
using UnihockeyStats.Domain.Enums;

namespace UnihockeyStats.Core.Application.Services;

public class StatisticsService : IStatisticsService
{
    private readonly IGameRepository _gameRepository;
    private readonly IEventRepository _eventRepository;
    private readonly IMapper _mapper;

    public StatisticsService(IGameRepository gameRepository, IEventRepository eventRepository, IMapper mapper)
    {
        _gameRepository = gameRepository;
        _eventRepository = eventRepository;
        _mapper = mapper;
    }

    public async Task<StatisticsDto> GetStatisticsAsync(int? gameId = null, CancellationToken cancellationToken = default)
    {
        var games = gameId.HasValue 
            ? new[] { await _gameRepository.GetByIdAsync(gameId.Value, cancellationToken) }.Where(g => g != null).Cast<Domain.Entities.Game>()
            : await _gameRepository.GetAllAsync(cancellationToken);

        var finishedGames = games.Where(g => g.Status == GameStatus.Finished).ToList();

        var statistics = new StatisticsDto
        {
            TotalGames = finishedGames.Count,
            Wins = 0, // TODO: Calculate based on goals
            Losses = 0, // TODO: Calculate based on goals
            Ties = 0, // TODO: Calculate based on goals
            TotalGoals = 0,
            TotalAssists = 0,
            TotalPenalties = 0
        };

        // Calculate statistics for each game
        foreach (var game in finishedGames)
        {
            var gameStats = new GameStatisticsDto
            {
                GameId = game.Id,
                Date = game.Date,
                Opponent = game.Opponent,
                Goals = 0,
                Assists = 0,
                Penalties = 0
            };

            var events = await _eventRepository.GetByGameIdAsync(game.Id, cancellationToken);
            
            foreach (var eventEntity in events)
            {
                switch (eventEntity.Type)
                {
                    case EventType.Goal:
                        statistics.TotalGoals++;
                        gameStats.Goals++;
                        break;
                    case EventType.Assist:
                        statistics.TotalAssists++;
                        gameStats.Assists++;
                        break;
                    case EventType.Penalty:
                        statistics.TotalPenalties++;
                        gameStats.Penalties++;
                        break;
                }
            }

            statistics.GameStats.Add(gameStats);
        }

        // TODO: Calculate top scorers and assists
        // This would require more complex queries to aggregate by player

        return statistics;
    }
}

