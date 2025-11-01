using Microsoft.AspNetCore.Mvc;
using UnihockeyStats.Core.Application.DTOs;
using UnihockeyStats.Core.Application.Interfaces;
using UnihockeyStats.Infrastructure.ML.Interfaces;

namespace UnihockeyStats.WebApi.Controllers;

[ApiController]
[Route("api/v1/[controller]")]
public class PredictionsController : ControllerBase
{
    private readonly IGameRepository _gameRepository;
    private readonly IPredictionService _predictionService;

    public PredictionsController(IGameRepository gameRepository, IPredictionService predictionService)
    {
        _gameRepository = gameRepository;
        _predictionService = predictionService;
    }

    [HttpGet("game/{gameId}")]
    public async Task<ActionResult<GameOutcomePredictionDto>> GetPrediction(int gameId, CancellationToken cancellationToken = default)
    {
        var game = await _gameRepository.GetByIdAsync(gameId, cancellationToken);
        if (game == null)
            return NotFound();

        if (!_predictionService.IsModelLoaded)
        {
            return Ok(new GameOutcomePredictionDto
            {
                IsAvailable = false,
                Message = "ML-Modell ist noch nicht trainiert. Bitte warten Sie, bis ausreichend Spiele beendet wurden."
            });
        }

        var prediction = await _predictionService.PredictAsync(game, cancellationToken);

        if (prediction == null)
        {
            return Ok(new GameOutcomePredictionDto
            {
                IsAvailable = false,
                Message = "Vorhersage konnte nicht generiert werden."
            });
        }

        return Ok(new GameOutcomePredictionDto
        {
            IsAvailable = true,
            WinProbability = prediction.WinProbability,
            LossProbability = prediction.LossProbability,
            PredictedWin = prediction.PredictedWin,
            Confidence = prediction.Confidence
        });
    }

    [HttpPost("train")]
    public async Task<ActionResult> TrainModel(CancellationToken cancellationToken = default)
    {
        // This endpoint would be used for training the model
        // For now, we return a placeholder
        return Ok(new { message = "Training wird durchgeführt..." });
    }
}

public class GameOutcomePredictionDto
{
    public bool IsAvailable { get; set; }
    public string? Message { get; set; }
    public float WinProbability { get; set; }
    public float LossProbability { get; set; }
    public bool PredictedWin { get; set; }
    public string Confidence { get; set; } = string.Empty;
}
