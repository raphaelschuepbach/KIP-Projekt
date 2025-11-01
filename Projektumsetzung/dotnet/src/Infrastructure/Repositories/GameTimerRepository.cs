using Microsoft.EntityFrameworkCore;
using UnihockeyStats.Core.Application.Interfaces;
using UnihockeyStats.Domain.Entities;
using UnihockeyStats.Infrastructure.Persistence;

namespace UnihockeyStats.Infrastructure.Repositories;

public class GameTimerRepository : IGameTimerRepository
{
    private readonly UnihockeyDbContext _context;

    public GameTimerRepository(UnihockeyDbContext context)
    {
        _context = context;
    }

    public async Task<GameTimer?> GetByGameIdAsync(int gameId, CancellationToken cancellationToken = default)
    {
        return await _context.GameTimers
            .Include(gt => gt.Game)
            .FirstOrDefaultAsync(gt => gt.GameId == gameId, cancellationToken);
    }

    public async Task<GameTimer> CreateAsync(GameTimer gameTimer, CancellationToken cancellationToken = default)
    {
        _context.GameTimers.Add(gameTimer);
        await _context.SaveChangesAsync(cancellationToken);
        return gameTimer;
    }

    public async Task<GameTimer> UpdateAsync(GameTimer gameTimer, CancellationToken cancellationToken = default)
    {
        _context.GameTimers.Update(gameTimer);
        await _context.SaveChangesAsync(cancellationToken);
        return gameTimer;
    }

    public async Task DeleteAsync(int id, CancellationToken cancellationToken = default)
    {
        var gameTimer = await _context.GameTimers
            .FirstOrDefaultAsync(gt => gt.Id == id, cancellationToken);
        
        if (gameTimer != null)
        {
            _context.GameTimers.Remove(gameTimer);
            await _context.SaveChangesAsync(cancellationToken);
        }
    }
}

