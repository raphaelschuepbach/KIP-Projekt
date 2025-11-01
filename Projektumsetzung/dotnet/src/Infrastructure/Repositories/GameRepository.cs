using Microsoft.EntityFrameworkCore;
using UnihockeyStats.Core.Application.Interfaces;
using UnihockeyStats.Domain.Entities;
using UnihockeyStats.Domain.Enums;
using UnihockeyStats.Infrastructure.Persistence;

namespace UnihockeyStats.Infrastructure.Repositories;

public class GameRepository : IGameRepository
{
    private readonly UnihockeyDbContext _context;

    public GameRepository(UnihockeyDbContext context)
    {
        _context = context;
    }

    public async Task<IEnumerable<Game>> GetAllAsync(CancellationToken cancellationToken = default)
    {
        return await _context.Games
            .Where(g => !g.IsDeleted)
            .Include(g => g.GamePlayers)
                .ThenInclude(gp => gp.Player)
            .Include(g => g.Events.Where(e => !e.IsDeleted))
            .OrderByDescending(g => g.Date)
            .ToListAsync(cancellationToken);
    }

    public async Task<Game?> GetByIdAsync(int id, CancellationToken cancellationToken = default)
    {
        return await _context.Games
            .Where(g => g.Id == id && !g.IsDeleted)
            .Include(g => g.GamePlayers.Where(gp => !gp.IsDeleted))
                .ThenInclude(gp => gp.Player)
            .Include(g => g.Events.Where(e => !e.IsDeleted))
            .FirstOrDefaultAsync(cancellationToken);
    }

    public async Task<Game?> GetLiveGameAsync(CancellationToken cancellationToken = default)
    {
        return await _context.Games
            .Where(g => g.Status == GameStatus.Running && !g.IsDeleted)
            .Include(g => g.GamePlayers.Where(gp => !gp.IsDeleted))
                .ThenInclude(gp => gp.Player)
            .Include(g => g.Events.Where(e => !e.IsDeleted))
            .FirstOrDefaultAsync(cancellationToken);
    }

    public async Task<Game> CreateAsync(Game game, CancellationToken cancellationToken = default)
    {
        _context.Games.Add(game);
        await _context.SaveChangesAsync(cancellationToken);
        return game;
    }

    public async Task<Game> UpdateAsync(Game game, CancellationToken cancellationToken = default)
    {
        _context.Games.Update(game);
        await _context.SaveChangesAsync(cancellationToken);
        return game;
    }

    public async Task DeleteAsync(int id, CancellationToken cancellationToken = default)
    {
        var game = await GetByIdAsync(id, cancellationToken);
        if (game != null)
        {
            game.IsDeleted = true;
            await _context.SaveChangesAsync(cancellationToken);
        }
    }

    public async Task<IEnumerable<Game>> GetUpdatedSinceAsync(DateTime since, CancellationToken cancellationToken = default)
    {
        return await _context.Games
            .Where(g => g.UpdatedAtUtc > since)
            .Include(g => g.GamePlayers.Where(gp => !gp.IsDeleted))
                .ThenInclude(gp => gp.Player)
            .Include(g => g.Events.Where(e => !e.IsDeleted))
            .OrderBy(g => g.UpdatedAtUtc)
            .ToListAsync(cancellationToken);
    }

    public async Task<IEnumerable<Game>> GetFinishedGamesAsync(CancellationToken cancellationToken = default)
    {
        return await _context.Games
            .Where(g => g.Status == GameStatus.Finished && !g.IsDeleted)
            .Include(g => g.GamePlayers.Where(gp => !gp.IsDeleted))
                .ThenInclude(gp => gp.Player)
            .Include(g => g.Events.Where(e => !e.IsDeleted))
            .OrderByDescending(g => g.Date)
            .ToListAsync(cancellationToken);
    }
}

