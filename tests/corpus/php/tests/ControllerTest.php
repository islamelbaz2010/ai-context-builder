<?php
use PHPUnit\Framework\TestCase;
use App\Controller;

class ControllerTest extends TestCase {
    public function testHello() {
        $c = new Controller();
        $this->assertEquals('hello', $c->hello());
    }
}
