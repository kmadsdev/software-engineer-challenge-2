<?php
declare(strict_types=1);
namespace App\Alert\Controller;

use App\Alert\DTO\CreateAlertDTO;
use App\Alert\DTO\UpdateAlertDTO;
use App\Alert\Service\AlertService;
use Hyperf\Di\Annotation\Inject;
use Hyperf\HttpServer\Annotation\Controller;
use Hyperf\HttpServer\Annotation\DeleteMapping;
use Hyperf\HttpServer\Annotation\GetMapping;
use Hyperf\HttpServer\Annotation\PatchMapping;
use Hyperf\HttpServer\Annotation\PostMapping;
use Hyperf\HttpServer\Annotation\PutMapping;
use Hyperf\HttpServer\Contract\RequestInterface;
use Psr\Http\Message\ResponseInterface;

#[Controller(prefix: 'alerts')]
class AlertController {
    #[Inject]
    private AlertService $service;

    #[Inject]
    private RequestInterface $request;

    #[GetMapping(path: '')]
    public function index(): array {
        return $this->service->list();
    }

    #[GetMapping(path: '{id:\d+}')]
    public function show(int $id): array|ResponseInterface {
        $alert = $this->service->find($id);
        if (! $alert) {
            return $this->notFound();
        }
        return $alert;
    }

    #[PostMapping(path: '')]
    public function create(): array {
        $dto = CreateAlertDTO::fromArray($this->request->all());
        return $this->service->create($dto->toArray());
    }

    #[PutMapping(path: '{id:\d+}')]
    public function update(int $id): array|ResponseInterface {
        $dto = UpdateAlertDTO::fromArray($this->request->all());
        $alert = $this->service->update($id, $dto->toArray());
        if (! $alert) {
            return $this->notFound();
        }
        return $alert;
    }

    #[DeleteMapping(path: '{id:\d+}')]
    public function destroy(int $id): array|ResponseInterface {
        if (! $this->service->delete($id)) {
            return $this->notFound();
        }
        return ['deleted' => true];
    }

    #[PatchMapping(path: '{id:\d+}/enable')]
    public function enable(int $id): array|ResponseInterface {
        $alert = $this->service->enable($id);
        if (! $alert) {
            return $this->notFound();
        }
        return $alert;
    }

    #[PatchMapping(path: '{id:\d+}/disable')]
    public function disable(int $id): array|ResponseInterface {
        $alert = $this->service->disable($id);
        if (! $alert) {
            return $this->notFound();
        }
        return $alert;
    }

    private function notFound(): ResponseInterface {
        return \Hyperf\Context\ApplicationContext::getContainer()
            ->get(\Hyperf\HttpServer\Contract\ResponseInterface::class)
            ->json(['error' => 'Alert not found'], 404);
    }
}
