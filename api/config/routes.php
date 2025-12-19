<?php
declare(strict_types=1);
use Hyperf\HttpServer\Router\Router;

Router::addRoute(['GET', 'POST', 'HEAD'], '/', 'App\Controller\IndexController@index');
Router::get('/favicon.ico', function () {
    return '';
});

// Note: All other routes are registered via Controller annotations:
// - /health (HealthController)
// - /metrics, /metrics/ingest (MetricsController)
// - /alerts/* (AlertController)
// - /incidents/* (IncidentController)
