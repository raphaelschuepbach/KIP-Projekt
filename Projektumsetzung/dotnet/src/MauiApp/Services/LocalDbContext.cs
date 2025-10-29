using Microsoft.EntityFrameworkCore;
using UnihockeyStats.Domain.Entities;
using UnihockeyStats.Domain.Enums;

namespace UnihockeyStats.MauiApp.Services;

public class LocalDbContext : DbContext
{
    public DbSet<LocalPlayer> Players { get; set; }
    public DbSet<LocalGame> Games { get; set; }
    public DbSet<LocalEvent> Events { get; set; }
    public DbSet<LocalGamePlayer> GamePlayers { get; set; }
    public DbSet<OutboxItem> OutboxItems { get; set; }

    protected override void OnConfiguring(DbContextOptionsBuilder optionsBuilder)
    {
        var dbPath = Path.Combine(FileSystem.AppDataDirectory, "unihockey_local.db");
        optionsBuilder.UseSqlite($"Data Source={dbPath}");
    }

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        base.OnModelCreating(modelBuilder);

        // Player configuration
        modelBuilder.Entity<LocalPlayer>(entity =>
        {
            entity.HasKey(e => e.Id);
            entity.Property(e => e.FirstName).HasMaxLength(50).IsRequired();
            entity.Property(e => e.LastName).HasMaxLength(50).IsRequired();
            entity.Property(e => e.Number).IsRequired();
            entity.Property(e => e.Position).HasConversion<string>().IsRequired();
            entity.Property(e => e.CreatedAtUtc).IsRequired();
            entity.Property(e => e.UpdatedAtUtc).IsRequired();
            entity.Property(e => e.IsDeleted).HasDefaultValue(false);
            entity.Property(e => e.SyncStatus).HasConversion<string>().HasDefaultValue("Synced");
            entity.Property(e => e.ClientUpdatedAtUtc);

            entity.HasIndex(e => new { e.Number }).IsUnique();
            entity.HasIndex(e => e.IsDeleted);
            entity.HasIndex(e => e.SyncStatus);
        });

        // Game configuration
        modelBuilder.Entity<LocalGame>(entity =>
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
            entity.Property(e => e.SyncStatus).HasConversion<string>().HasDefaultValue("Synced");
            entity.Property(e => e.ClientUpdatedAtUtc);

            entity.HasIndex(e => e.Status);
            entity.HasIndex(e => e.IsDeleted);
            entity.HasIndex(e => e.Date);
            entity.HasIndex(e => e.SyncStatus);
        });

        // Event configuration
        modelBuilder.Entity<LocalEvent>(entity =>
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
            entity.Property(e => e.SyncStatus).HasConversion<string>().HasDefaultValue("Synced");
            entity.Property(e => e.ClientUpdatedAtUtc);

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
            entity.HasIndex(e => e.SyncStatus);
        });

        // GamePlayer configuration
        modelBuilder.Entity<LocalGamePlayer>(entity =>
        {
            entity.HasKey(e => e.Id);
            entity.Property(e => e.GameId).IsRequired();
            entity.Property(e => e.PlayerId).IsRequired();
            entity.Property(e => e.IsStarting).HasDefaultValue(true);
            entity.Property(e => e.IsActive).HasDefaultValue(true);
            entity.Property(e => e.UpdatedAtUtc).IsRequired();
            entity.Property(e => e.IsDeleted).HasDefaultValue(false);
            entity.Property(e => e.SyncStatus).HasConversion<string>().HasDefaultValue("Synced");
            entity.Property(e => e.ClientUpdatedAtUtc);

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
            entity.HasIndex(e => e.SyncStatus);
        });

        // OutboxItem configuration
        modelBuilder.Entity<OutboxItem>(entity =>
        {
            entity.HasKey(e => e.Id);
            entity.Property(e => e.EntityType).HasMaxLength(50).IsRequired();
            entity.Property(e => e.Operation).HasMaxLength(50).IsRequired();
            entity.Property(e => e.Data).IsRequired();
            entity.Property(e => e.CreatedAtUtc).IsRequired();
            entity.Property(e => e.Status).HasConversion<string>().HasDefaultValue("Pending");

            entity.HasIndex(e => e.Status);
            entity.HasIndex(e => e.CreatedAtUtc);
        });
    }
}
