<?php
declare(strict_types=1);
namespace App\Alert\Service;
use App\Alert\Repository\AlertRepository;
use Hyperf\Di\Annotation\Inject;
class AlertSeedService {
    #[Inject]
    private AlertRepository $repository;
    public function seedFromCsv(string $path): void {
        if (! file_exists($path)) { throw new \RuntimeException("CSV not found: {$path}"); }

        $rows = array_map('str_getcsv', file($path));
        $header = array_shift($rows);

        foreach ($rows as $row) {
            $data = array_combine($header, $row);

            $this->repository->create([
                'name' => $data['name'],
                'metric' => $data['metric'],
                'operator' => $data['operator'],
                'threshold' => (float) $data['threshold'],
                'enabled' => (bool) $data['enabled'],
            ]);
        }
    }
}
