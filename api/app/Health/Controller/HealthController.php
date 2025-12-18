<?php
declare(strict_types=1);
namespace App\Health\Controller;
use Hyperf\HttpServer\Annotation\Controller;
use Hyperf\HttpServer\Annotation\RequestMapping;

#[Controller(prefix: "health")]
class HealthController {
    #[RequestMapping(path: "", methods: "GET")]
    public function check() {
        return [
            'status' => 'ok',
        ];
    }
}
