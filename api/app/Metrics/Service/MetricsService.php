<?php
declare(strict_types=1);
namespace App\Metrics\Service;

use App\Alert\Service\AlertService;
use App\Incident\Service\IncidentService;
use Hyperf\Di\Annotation\Inject;

class MetricsService {
    #[Inject]
    private AlertService $alertService;

    #[Inject]
    private IncidentService $incidentService;

    /**
    * Ingest a metric, evaluate enabled alerts, and create incidents for any triggered alerts.
    * @param array{metricName: string, appName: string, value: float|int} $payload
    * @return array{status: string, incidents_created: int, triggered_alert_ids: int[]}
    */

    public function ingest(array $payload): array {
        $metricName = (string) ($payload['metricName'] ?? '');
        $appName = (string) ($payload['appName'] ?? '');
        $value = (float) ($payload['value'] ?? 0);

        // Evaluate the metric against enabled alerts
        $triggeredAlertIds = $this->alertService->evaluate($metricName, $value);

        // Create an incident for each triggered alert
        foreach ($triggeredAlertIds as $alertId) {
            $this->incidentService->register([
                'metric_name' => $metricName,
                'app_name' => $appName,
                'value' => $value,
                'alert_id' => $alertId,
            ]);
        }

        return [
            'status' => 'ok',
            'incidents_created' => count($triggeredAlertIds),
            'triggered_alert_ids' => $triggeredAlertIds,
        ];
    }

    /**
    * Export metrics in Prometheus format (placeholder).
    */
    public function export(): string {
        $lines = [
            '# HELP app_requests_total Total HTTP requests processed',
            '# TYPE app_requests_total counter',
            'app_requests_total 1',
            '',
            '# HELP app_health Application health status (1 = healthy)',
            '# TYPE app_health gauge',
            'app_health 1',
        ];

        return implode("\n", $lines) . "\n";
    }
}
