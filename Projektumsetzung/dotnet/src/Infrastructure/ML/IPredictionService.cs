using UnihockeyStats.Domain.Entities;

namespace UnihockeyStats.Infrastructure.ML.Interfaces;

public interface IPredictionService
{
    Task<GameOutcomePrediction?> PredictAsync(Game game, CancellationToken cancellationToken = default);
    bool IsModelLoaded { get; }
}

public class GameOutcomePrediction
{
    public float WinProbability { get; set; }
    public float LossProbability { get; set; }
    public bool PredictedWin { get; set; }
    public string Confidence { get; set; } = string.Empty;
}
