using Microsoft.AspNetCore.Mvc;
using UnihockeyStats.Core.Application.DTOs;
using UnihockeyStats.Core.Application.Interfaces;

namespace UnihockeyStats.WebApi.Controllers;

[ApiController]
[Route("api/v1/[controller]")]
public class StatisticsController : ControllerBase
{
    private readonly IStatisticsService _statisticsService;

    public StatisticsController(IStatisticsService statisticsService)
    {
        _statisticsService = statisticsService;
    }

    [HttpGet("summary")]
    public async Task<ActionResult<StatisticsDto>> GetStatistics(
        [FromQuery] int? gameId = null, 
        CancellationToken cancellationToken = default)
    {
        var statistics = await _statisticsService.GetStatisticsAsync(gameId, cancellationToken);
        return Ok(statistics);
    }
}

