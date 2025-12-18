<?php
declare(strict_types=1);
namespace App\Incident\Model;
use Hyperf\DbConnection\Model\Model;

class Incident extends Model {
    protected ?string $table = 'incidents';

    public bool $timestamps = false;

    protected array $fillable = [
        'metric_name',
        'app_name',
        'value',
        'alert_id',
    ];
}
