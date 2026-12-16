// SPDX-License-Identifier: MIT
pragma solidity >=0.8.27 <0.10.0;

// Pokazni ugovor: registracija u dva koraka (obveza i otkrivanje) protiv preduhitrivanja.
// Obveza veže pozivatelja, sažetak i tajnu, pa je tuđa kopija neupotrebljiva.
contract RegistarSObvezom {
    mapping(bytes32 => uint256) public blokObveze;      // obveza => broj bloka
    mapping(bytes32 => address) public prviVlasnik;     // sažetak => vlasnik

    event Obvezano(address indexed pozivatelj, bytes32 obveza);
    event Registriran(bytes32 indexed sazetak, address indexed vlasnik);

    error ObvezaPostoji();
    error NemaObveze();
    error PreranoOtkrivanje();
    error VecRegistriran(bytes32 sazetak);

    function obvezi(bytes32 obveza) external {
        // Bez ove provjere C ponovno pošalje tuđu obvezu, pomakne joj blok i tako odgodi otkrivanje.
        require(blokObveze[obveza] == 0, ObvezaPostoji());
        blokObveze[obveza] = block.number;
        emit Obvezano(msg.sender, obveza);
    }

    function otkrij(bytes32 sazetak, bytes32 tajna) external {
        bytes32 obveza = keccak256(abi.encode(msg.sender, sazetak, tajna));
        uint256 blok = blokObveze[obveza];
        require(blok != 0, NemaObveze());
        require(block.number > blok, PreranoOtkrivanje());
        require(prviVlasnik[sazetak] == address(0), VecRegistriran(sazetak));
        prviVlasnik[sazetak] = msg.sender;
        emit Registriran(sazetak, msg.sender);
    }
}
