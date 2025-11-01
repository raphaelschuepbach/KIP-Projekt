using Microsoft.EntityFrameworkCore;
using UnihockeyStats.Domain.Entities;

namespace UnihockeyStats.Infrastructure.Persistence;

public class UnihockeyDbContext : DbContext
{
    public UnihockeyDbContext(DbContextOptions<UnihockeyDbContext> options) : base(options)
    {
    }

    public DbSet<Player> Players { get; set; }
    public DbSet<Game> Games { get; set; }
    public DbSet<Event> Events { get; set; }
    public DbSet<GamePlayer> GamePlayers { get; set; }
    public DbSet<GameTimer> GameTimers { get; set; }

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        base.OnModelCreating(modelBuilder);

        // Player configuration
        modelBuilder.Entity<Player>(entity =>
        {
            entity.HasKey(e => e.Id);
            entity.Property(e => e.FirstName).HasMaxLength(50).IsRequired();
            entity.Property(e => e.LastName).HasMaxLength(50).IsRequired();
            entity.Property(e => e.Number).IsRequired();
            entity.Property(e => e.Position).HasConversion<string>().IsRequired();
            entity.Property(e => e.CreatedAtUtc).IsRequired();
            entity.Property(e => e.UpdatedAtUtc).IsRequired();
            entity.Property(e => e.IsDeleted).HasDefaultValue(false);

            entity.HasIndex(e => new { e.Number }).IsUnique();
            entity.HasIndex(e => e.IsDeleted);
        });

        // Game configuration
        modelBuilder.Entity<Game>(entity =>
        {
            entity.HasKey(e => e.Id);
            entity.Property(e => e.Date).IsRequired();
            entity.Property(e => e.Opponent).HasMaxLength(100).IsRequired();
            entity.Property(e => e.Home).HasDefaultValue(true);
            entity.Property(e => e.Status).HasConversion<string>().IsRequired();
            entity.Property(e => e.CurrentPeriod).HasConversion<string>().IsRequired();
            entity.Property(e => e.CreatedAtUtc).IsRequired();
            entity.Property(e => e.UpdatedAtUtc).IsRequired();
            entity.Property(e => e.IsDeleted).HasDefaultValue(false);

            entity.HasIndex(e => e.Status);
            entity.HasIndex(e => e.IsDeleted);
            entity.HasIndex(e => e.Date);
        });

        // Event configuration
        modelBuilder.Entity<Event>(entity =>
        {
            entity.HasKey(e => e.Id);
            entity.Property(e => e.GameId).IsRequired();
            entity.Property(e => e.Type).HasConversion<string>().IsRequired();
            entity.Property(e => e.Period).HasConversion<string>().IsRequired();
            entity.Property(e => e.GameTimeSeconds).IsRequired();
            entity.Property(e => e.TimestampUtc).IsRequired();
            entity.Property(e => e.MetaJson).HasDefaultValue("{}");
            entity.Property(e => e.UpdatedAtUtc).IsRequired();
            entity.Property(e => e.IsDeleted).HasDefaultValue(false);

            entity.HasOne(e => e.Game)
                .WithMany(g => g.Events)
                .HasForeignKey(e => e.GameId)
                .OnDelete(DeleteBehavior.Cascade);

            entity.HasOne(e => e.Player)
                .WithMany(p => p.Events)
                .HasForeignKey(e => e.PlayerId)
                .OnDelete(DeleteBehavior.SetNull);

            entity.HasIndex(e => e.GameId);
            entity.HasIndex(e => e.PlayerId);
            entity.HasIndex(e => e.IsDeleted);
            entity.HasIndex(e => e.TimestampUtc);
        });

        // GamePlayer configuration
        modelBuilder.Entity<GamePlayer>(entity =>
        {
            entity.HasKey(e => e.Id);
            entity.Property(e => e.GameId).IsRequired();
            entity.Property(e => e.PlayerId).IsRequired();
            entity.Property(e => e.IsStarting).HasDefaultValue(true);
            entity.Property(e => e.IsActive).HasDefaultValue(true);
            entity.Property(e => e.UpdatedAtUtc).IsRequired();
            entity.Property(e => e.IsDeleted).HasDefaultValue(false);

            entity.HasOne(e => e.Game)
                .WithMany(g => g.GamePlayers)
                .HasForeignKey(e => e.GameId)
                .OnDelete(DeleteBehavior.Cascade);

            entity.HasOne(e => e.Player)
                .WithMany(p => p.GamePlayers)
                .HasForeignKey(e => e.PlayerId)
                .OnDelete(DeleteBehavior.Cascade);

            entity.HasIndex(e => e.GameId);
            entity.HasIndex(e => e.PlayerId);
            entity.HasIndex(e => e.IsDeleted);
        });

        // GameTimer configuration
        modelBuilder.Entity<GameTimer>(entity =>
        {
            entity.HasKey(e => e.Id);
            entity.Property(e => e.GameId).IsRequired();
            entity.Property(e => e.Status).HasConversion<string>().IsRequired();
            entity.Property(e => e.CurrentPeriod).HasConversion<string>().IsRequired();
            entity.Property(e => e.UpdatedAtUtc).IsRequired();

            entity.HasOne(e => e.Game)
                .WithOne()
                .HasForeignKey<GameTimer>(e => e.GameId)
                .OnDelete(DeleteBehavior.Cascade);

            entity.HasIndex(e => e.GameId).IsUnique();
        });
    }

    public override int SaveChanges()
    {
        UpdateTimestamps();
        return base.SaveChanges();
    }

    public override async Task<int> SaveChangesAsync(CancellationToken cancellationToken = default)
    {
        UpdateTimestamps();
        return await base.SaveChangesAsync(cancellationToken);
    }

    private void UpdateTimestamps()
    {
        var entries = ChangeTracker.Entries()
            .Where(e => e.State == EntityState.Added || e.State == EntityState.Modified);

        foreach (var entry in entries)
        {
            if (entry.Entity is Player || entry.Entity is Game || entry.Entity is Event || entry.Entity is GamePlayer)
            {
                entry.Property("UpdatedAtUtc").CurrentValue = DateTime.UtcNow;
            }
        }
    }
}

