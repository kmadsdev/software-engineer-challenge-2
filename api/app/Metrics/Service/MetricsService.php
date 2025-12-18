<?php
declare(strict_types=1);
namespace App\Metrics\Service;

class MetricsService {
    public function export(): string {
        return "# HELP app_requests_total\n# TYPE app_requests_total counter\napp_requests_total 1\n";
    }
}
