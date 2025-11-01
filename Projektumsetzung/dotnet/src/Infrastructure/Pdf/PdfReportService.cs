using QuestPDF.Fluent;
using QuestPDF.Helpers;
using QuestPDF.Infrastructure;
using UnihockeyStats.Core.Application.DTOs;
using UnihockeyStats.Core.Application.Interfaces;
using UnihockeyStats.Domain.Enums;

namespace UnihockeyStats.Infrastructure.Pdf;

public interface IPdfReportService
{
    Task<string> GenerateGameReportAsync(GameDto game, StatisticsDto statistics, CancellationToken cancellationToken = default);
    byte[]? GetReportBytes(int gameId);
    bool ReportExists(int gameId);
}

public class PdfReportService : IPdfReportService
{
    private readonly string _reportsDirectory;

    public PdfReportService()
    {
        _reportsDirectory = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "reports");
        Directory.CreateDirectory(_reportsDirectory);
        QuestPDF.Settings.License = LicenseType.Community;
    }

    public async Task<string> GenerateGameReportAsync(GameDto game, StatisticsDto statistics, CancellationToken cancellationToken = default)
    {
        var reportPath = Path.Combine(_reportsDirectory, $"game_{game.Id}_report.pdf");

        var document = Document.Create(container =>
        {
            container.Page(page =>
            {
                page.Size(PageSizes.A4);
                page.Margin(2, Unit.Centimetre);
                page.PageColor(Colors.White);
                page.DefaultTextStyle(x => x.FontSize(12));

                page.Header()
                    .Column(column =>
                    {
                        column.Item().AlignCenter().Text($"Spielbericht - {game.Opponent}")
                            .FontSize(20)
                            .Bold();

                        column.Item().AlignCenter().Text(game.Date.ToString("dd.MM.yyyy HH:mm"))
                            .FontSize(12);
                        column.Item().PaddingBottom(10);
                    });

                page.Content()
                    .PaddingVertical(1, Unit.Centimetre)
                    .Column(column =>
                    {
                        // Game Information
                        column.Item().Text("Spielinformationen")
                            .FontSize(16)
                            .Bold();
                        column.Item().PaddingBottom(5);

                        column.Item().Text($"Gegner: {game.Opponent}");
                        column.Item().Text($"Ort: {(game.Home ? "Heim" : "Auswärts")}");
                        column.Item().Text($"Status: {game.Status}");
                        column.Item().PaddingBottom(15);

                        // Statistics
                        column.Item().Text("Statistiken")
                            .FontSize(16)
                            .Bold();
                        column.Item().PaddingBottom(5);

                        column.Item().Text($"Tore: {statistics.TotalGoals}");
                        column.Item().Text($"Assists: {statistics.TotalAssists}");
                        column.Item().Text($"Strafen: {statistics.TotalPenalties}");
                        column.Item().PaddingBottom(15);

                        // Events Timeline
                        if (game.Events.Any())
                        {
                            column.Item().Text("Events-Timeline")
                                .FontSize(16)
                                .Bold();
                            column.Item().PaddingBottom(5);

                            column.Item().Table(table =>
                            {
                                table.ColumnsDefinition(columns =>
                                {
                                    columns.RelativeColumn(2);
                                    columns.RelativeColumn(2);
                                    columns.RelativeColumn(3);
                                    columns.RelativeColumn(3);
                                });

                                table.Header(header =>
                                {
                                    header.Cell().Element(CellStyle).Text("Zeit");
                                    header.Cell().Element(CellStyle).Text("Periode");
                                    header.Cell().Element(CellStyle).Text("Event");
                                    header.Cell().Element(CellStyle).Text("Spieler");
                                });

                                foreach (var eventItem in game.Events.OrderBy(e => e.GameTimeSeconds))
                                {
                                    table.Cell().Element(CellStyle).Text(eventItem.DisplayTime);
                                    table.Cell().Element(CellStyle).Text(eventItem.Period.ToString());
                                    table.Cell().Element(CellStyle).Text(eventItem.Type.ToString());
                                    table.Cell().Element(CellStyle).Text(eventItem.Player?.DisplayName ?? "-");
                                }
                            });
                        }
                    });

                page.Footer()
                    .AlignCenter()
                    .Text(x =>
                    {
                        x.Span("Seite ");
                        x.CurrentPageNumber();
                        x.Span(" von ");
                        x.TotalPages();
                    });
            });
        });

        document.GeneratePdf(reportPath);
        await Task.CompletedTask;

        return reportPath;
    }

    private IContainer CellStyle(IContainer container)
    {
        return container
            .Border(1)
            .Padding(5)
            .Background(Colors.Grey.Lighten4);
    }

    public byte[]? GetReportBytes(int gameId)
    {
        var reportPath = Path.Combine(_reportsDirectory, $"game_{gameId}_report.pdf");
        if (!File.Exists(reportPath))
            return null;

        return File.ReadAllBytes(reportPath);
    }

    public bool ReportExists(int gameId)
    {
        var reportPath = Path.Combine(_reportsDirectory, $"game_{gameId}_report.pdf");
        return File.Exists(reportPath);
    }
}
