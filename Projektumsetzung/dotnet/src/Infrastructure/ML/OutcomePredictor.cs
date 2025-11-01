using Microsoft.ML;
using Microsoft.ML.Data;
using Microsoft.ML.Trainers;
using UnihockeyStats.Domain.Entities;
using UnihockeyStats.Domain.Enums;
using UnihockeyStats.Infrastructure.ML.Interfaces;
using UnihockeyStats.Infrastructure.Persistence;

namespace UnihockeyStats.Infrastructure.ML;

public class OutcomePredictor : IPredictionService
{
    private readonly MLContext _mlContext;
    private ITransformer? _model;
    private readonly string _modelPath;
    private bool _isModelLoaded = false;

    public bool IsModelLoaded => _isModelLoaded;

    public OutcomePredictor()
    {
        _mlContext = new MLContext(seed: 0);
        _modelPath = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "models", "game_outcome_model.zip");
        LoadModel();
    }

    public async Task<GameOutcomePrediction?> PredictAsync(Game game, CancellationToken cancellationToken = default)
    {
        if (!_isModelLoaded)
        {
            return null; // Model not trained yet
        }

        try
        {
            var features = ExtractFeatures(game);
            var predictionEngine = _mlContext.Model.CreatePredictionEngine<GameFeatures, OutcomePrediction>(_model!);
            var prediction = predictionEngine.Predict(features);

            var winProbability = Math.Max(0, Math.Min(1, prediction.WinProbability));
            var lossProbability = 1 - winProbability;

            return new GameOutcomePrediction
            {
                WinProbability = winProbability,
                LossProbability = lossProbability,
                PredictedWin = winProbability > 0.5f,
                Confidence = GetConfidenceLevel(winProbability)
            };
        }
        catch (Exception ex)
        {
            Console.WriteLine($"Error predicting game outcome: {ex.Message}");
            return null;
        }
    }

    private GameFeatures ExtractFeatures(Game game)
    {
        var events = game.Events.Where(e => !e.IsDeleted).ToList();

        // Calculate goals per period
        var goalsPeriod1 = events.Count(e => e.Period == Period.First && e.Type == EventType.Goal);
        var goalsPeriod2 = events.Count(e => e.Period == Period.Second && e.Type == EventType.Goal);
        var goalsPeriod3 = events.Count(e => e.Period == Period.Third && e.Type == EventType.Goal);

        // Calculate total stats
        var totalGoals = events.Count(e => e.Type == EventType.Goal);
        var totalShots = events.Count(e => e.Type == EventType.Plus);
        var totalPenalties = events.Count(e => e.Type == EventType.Penalty);
        var totalAssists = events.Count(e => e.Type == EventType.Assist);

        // Game progress (0-1 based on current period)
        var progress = game.CurrentPeriod switch
        {
            Period.First => 0.33f,
            Period.Second => 0.66f,
            Period.Third => 1.0f,
            Period.Overtime => 1.0f,
            _ => 0.0f
        };

        return new GameFeatures
        {
            IsHome = game.Home ? 1f : 0f,
            GoalsPeriod1 = goalsPeriod1,
            GoalsPeriod2 = goalsPeriod2,
            GoalsPeriod3 = goalsPeriod3,
            TotalGoals = totalGoals,
            TotalShots = totalShots,
            TotalPenalties = totalPenalties,
            TotalAssists = totalAssists,
            GameProgress = progress
        };
    }

    private string GetConfidenceLevel(float probability)
    {
        var confidence = Math.Abs(probability - 0.5f) * 2; // 0-1 scale
        return confidence switch
        {
            >= 0.8f => "Sehr hoch",
            >= 0.6f => "Hoch",
            >= 0.4f => "Mittel",
            _ => "Niedrig"
        };
    }

    private void LoadModel()
    {
        try
        {
            if (File.Exists(_modelPath))
            {
                _model = _mlContext.Model.Load(_modelPath, out var inputSchema);
                _isModelLoaded = true;
            }
        }
        catch (Exception ex)
        {
            Console.WriteLine($"Error loading model: {ex.Message}");
        }
    }

    public static ITransformer TrainModel(MLContext mlContext, IEnumerable<GameTrainingData> trainingData)
    {
        var dataView = mlContext.Data.LoadFromEnumerable(trainingData);

        // Split data
        var trainTestSplit = mlContext.Data.TrainTestSplit(dataView, testFraction: 0.2);
        var trainData = trainTestSplit.TrainSet;
        var testData = trainTestSplit.TestSet;

        // Feature pipeline
        var pipeline = mlContext.Transforms.Concatenate(
                "Features",
                nameof(GameFeatures.IsHome),
                nameof(GameFeatures.GoalsPeriod1),
                nameof(GameFeatures.GoalsPeriod2),
                nameof(GameFeatures.GoalsPeriod3),
                nameof(GameFeatures.TotalGoals),
                nameof(GameFeatures.TotalShots),
                nameof(GameFeatures.TotalPenalties),
                nameof(GameFeatures.TotalAssists),
                nameof(GameFeatures.GameProgress))
            .Append(mlContext.BinaryClassification.Trainers.SdcaLogisticRegression(
                labelColumnName: nameof(GameTrainingData.IsWin),
                featureColumnName: "Features"));

        // Train
        var model = pipeline.Fit(trainData);

        // Evaluate
        var predictions = model.Transform(testData);
        var metrics = mlContext.BinaryClassification.Evaluate(predictions, labelColumnName: nameof(GameTrainingData.IsWin));

        Console.WriteLine($"Model Accuracy: {metrics.Accuracy:P2}");
        Console.WriteLine($"Area Under ROC Curve: {metrics.AreaUnderRocCurve:P2}");

        return model;
    }
}

// Training data structures
public class GameFeatures
{
    public float IsHome { get; set; }
    public float GoalsPeriod1 { get; set; }
    public float GoalsPeriod2 { get; set; }
    public float GoalsPeriod3 { get; set; }
    public float TotalGoals { get; set; }
    public float TotalShots { get; set; }
    public float TotalPenalties { get; set; }
    public float TotalAssists { get; set; }
    public float GameProgress { get; set; }
}

public class GameTrainingData : GameFeatures
{
    public bool IsWin { get; set; } // Label
}

public class OutcomePrediction
{
    [ColumnName("Probability")]
    public float WinProbability { get; set; }

    [ColumnName("PredictedLabel")]
    public bool PredictedWin { get; set; }
}
