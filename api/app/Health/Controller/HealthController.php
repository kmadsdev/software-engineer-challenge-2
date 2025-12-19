<?php
declare(strict_types=1);
namespace App\Health\Controller;
use Hyperf\DbConnection\Db;
use Hyperf\HttpServer\Annotation\Controller;
use Hyperf\HttpServer\Annotation\GetMapping;

#[Controller(prefix: 'health')]
class HealthController {
    #[GetMapping(path: '')]
    public function check(): array {
        $dbOk = false;
        try {
            Db::select('SELECT 1');
            $dbOk = true;
        } catch (\Throwable) {
            // database unreachable
        }

        return [
            'status' => $dbOk ? 'ok' : 'degraded',
            'database' => $dbOk,
            'timestamp' => date('c'),
        ];
    }
}
