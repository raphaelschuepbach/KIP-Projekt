using Microsoft.ML;
using Microsoft.EntityFrameworkCore;
using UnihockeyStats.Domain.Enums;
using UnihockeyStats.Infrastructure.ML;
using UnihockeyStats.Infrastructure.Persistence;

namespace UnihockeyStats.Infrastructure.ML.Services;

public class ModelTrainingService
{
    private readonly UnihockeyDbContext _context;
    private readonly MLContext _mlContext;
    private readonly string _modelDirectory;

    public ModelTrainingService(UnihockeyDbContext context)
    {
        _context = context;
        _mlContext = new MLContext(seed: 0);
        _modelDirectory = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "models");
        Directory.CreateDirectory(_modelDirectory);
    }

    public async Task TrainGameOutcomeModelAsync(CancellationToken cancellationToken = default)
    {
        try
        {
            // Load finished games for training
            var finishedGames = await _context.Games
                .Where(g => g.Status == GameStatus.Finished && !g.IsDeleted)
                .Include(g => g.Events.Where(e => !e.IsDeleted))
                .ToListAsync(cancellationToken);

            if (finishedGames.Count < 10)
            {
                Console.WriteLine("Not enough games for training. Need at least 10 finished games.");
                return;
            }

            // Convert to training data
            var trainingData = finishedGames.Select(game =>
            {
                var events = game.Events.Where(e => !e.IsDeleted).ToList();

                var goalsPeriod1 = events.Count(e => e.Period == Period.First && e.Type == EventType.Goal);
                var goalsPeriod2 = events.Count(e => e.Period == Period.Second && e.Type == EventType.Goal);
                var goalsPeriod3 = events.Count(e => e.Period == Period.Third && e.Type == EventType.Goal);

                // TODO: Determine win/loss based on actual game result
                // For now, we'll use a heuristic: if home game and more goals, consider it a win
                // This needs to be improved with actual game scores
                var isWin = true; // Placeholder - needs actual game result

                return new GameTrainingData
                {
                    IsHome = game.Home ? 1f : 0f,
                    GoalsPeriod1 = goalsPeriod1,
                    GoalsPeriod2 = goalsPeriod2,
                    GoalsPeriod3 = goalsPeriod3,
                    TotalGoals = events.Count(e => e.Type == EventType.Goal),
                    TotalShots = events.Count(e => e.Type == EventType.Plus),
                    TotalPenalties = events.Count(e => e.Type == EventType.Penalty),
                    TotalAssists = events.Count(e => e.Type == EventType.Assist),
                    GameProgress = 1.0f, // Finished game
                    IsWin = isWin
                };
            }).ToList();

            // Train model
            var model = OutcomePredictor.TrainModel(_mlContext, trainingData);

            // Save model
            var modelPath = Path.Combine(_modelDirectory, "game_outcome_model.zip");
            var schema = _mlContext.Data.LoadFromEnumerable(trainingData).Schema;
            using var fs = File.Create(modelPath);
            _mlContext.Model.Save(model, schema, fs);

            Console.WriteLine($"Model trained and saved to {modelPath}");
        }
        catch (Exception ex)
        {
            Console.WriteLine($"Error training model: {ex.Message}");
            throw;
        }
    }
}
